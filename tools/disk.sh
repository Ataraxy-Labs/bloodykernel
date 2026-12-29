#!/bin/sh
# disk.sh FOLDER OUT.ext4   makes a disk for the machine from FOLDER/Dockerfile.
# With docker: no root needed. Without docker: start it with sudo, on x86-64 Linux with curl and mkfs.ext4. Then it does the few steps of our Dockerfiles itself (FROM, RUN and COPY, each on one line)
set -e; case "$2" in /*) O=$2;; *) O=$PWD/$2;; esac; cd "$(dirname "$0")/.."; F=$1; N=bloodykernel-$(basename "$F"); T=$(mktemp -d); mkdir -p "$(dirname "$O")"
if command -v docker > /dev/null; then
  trap 'rm -rf "$T"; docker rm -f $N-$$ > /dev/null 2>&1 || true' EXIT
  docker build -q --platform linux/amd64 -t $N -f "$F/Dockerfile" . > /dev/null
  docker create --platform linux/amd64 --name $N-$$ $N true > /dev/null; docker export $N-$$ -o "$T/tree.tar"
  # the files are laid out inside a container, so that they keep their owners
  docker run --rm -v "$T:/in:ro" -v "$(dirname "$O"):/out" -e NAME="$(basename "$O")" -e WHO="$(id -u):$(id -g)" alpine:3.20 sh -c '
    apk add -q --no-cache e2fsprogs tar && mkdir /t && tar xf /in/tree.tar -C /t && rm -f /t/.dockerenv && mkdir -p /t/proc /t/sys /t/dev /t/tmp &&
    printf "127.0.0.1 localhost\n" > /t/etc/hosts && m=$(($(du -sm /t | cut -f1) * 5 / 4 + 64)) && rm -f /out/$NAME && truncate -s ${m}M /out/$NAME && mkfs.ext4 -q -F -d /t /out/$NAME && chown $WHO /out/$NAME'
  ls -l "$O"; exit
fi

[ "$(id -u)" = 0 ] || { echo "disk.sh: there is no docker here. Without it this needs root: sudo $0 $*"; exit 1; }
[ "$(uname -sm)" = "Linux x86_64" ] || { echo "disk.sh: without docker this works on x86-64 Linux only"; exit 1; }
for t in curl mkfs.ext4 sha256sum tar; do command -v $t > /dev/null || { echo "disk.sh: $t is missing"; exit 1; }; done
R=$T/tree; mkdir "$R"; mounted=; trap '[ -z "$mounted" ] || umount "$R/proc"; rm -rf --one-file-system "$T"' EXIT
while read -r word rest; do case $word in
  FROM)
    case $rest in
      alpine:3.20) U=https://dl-cdn.alpinelinux.org/alpine/v3.20/releases/x86_64/alpine-minirootfs-3.20.10-x86_64.tar.gz; S=0d44a414245f043ae56872a23762e6c9bee585da2cbe4aa81cbd0331eaf53223;;
      ubuntu:24.04) U=https://cdimage.ubuntu.com/ubuntu-base/releases/24.04/release/ubuntu-base-24.04.5-base-amd64.tar.gz; S=e77b6f10c2590cef872b33ee9f635a0e3fd1f57fb074c0e52b5c7f56147a0c86;;
      *) echo "disk.sh: without docker only alpine:3.20 and ubuntu:24.04 are known, not $rest"; exit 1;;
    esac
    curl -fsSo "$T/base" "$U"; echo "$S  $T/base" | sha256sum -c --quiet; tar xzf "$T/base" -C "$R"; rm "$T/base"
    rm -f "$R/etc/resolv.conf"; cp /etc/resolv.conf "$R/etc/resolv.conf"; mkdir -p "$R/proc" "$R/sys" "$R/dev" "$R/tmp"
    [ -c "$R/dev/null" ] || { rm -f "$R/dev/null"; mknod -m 666 "$R/dev/null" c 1 3; }
    if [ "$rest" = ubuntu:24.04 ]; then # as in docker's image: nothing is started while it is installed, and there is a user 1000
      printf '#!/bin/sh\nexit 101\n' > "$R/usr/sbin/policy-rc.d"; chmod 755 "$R/usr/sbin/policy-rc.d"; grep -q ':1000:' "$R/etc/passwd" || chroot "$R" /usr/sbin/useradd -u 1000 -m -s /bin/bash ubuntu
    fi
    mount -t proc proc "$R/proc"; mounted=1;;
  RUN) chroot "$R" /usr/bin/env -i HOME=/root PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin /bin/sh -c "$rest" < /dev/null;;
  COPY)
    set -- $rest; for to; do :; done; case $to in */) mkdir -p "$R$to";; esac
    while [ $# -gt 1 ]; do if [ -d "$1" ]; then mkdir -p "$R$to"; cp -r "$1/." "$R$to"; else cp "$1" "$R$to"; fi; shift; done;;
  ''|'#'*) ;;
  *) echo "disk.sh: without docker $word is not known"; exit 1;;
esac; done < "$F/Dockerfile"
umount "$R/proc"; mounted=; : > "$R/etc/resolv.conf"; printf '127.0.0.1 localhost\n' > "$R/etc/hosts"; chown -R 0:0 "$R/sbin/start"
rm -f "$O"; truncate -s $(($(du -sm "$R" | cut -f1) * 5 / 4 + 64))M "$O"; mkfs.ext4 -q -F -d "$R" "$O"; [ -z "$SUDO_UID" ] || chown "$SUDO_UID:$SUDO_GID" "$O"
ls -l "$O"
