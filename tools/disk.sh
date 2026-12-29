#!/bin/sh
# disk.sh FOLDER OUT.ext4   makes a disk for the machine from FOLDER/Dockerfile. Needs docker; no root
set -e; cd "$(dirname "$0")/.."; F=$1; case "$2" in /*) O=$2;; *) O=$PWD/$2;; esac; N=bloodykernel-$(basename "$F"); T=$(mktemp -d)
mkdir -p "$(dirname "$O")"; trap 'rm -rf "$T"; docker rm -f $N-$$ > /dev/null 2>&1 || true' EXIT
docker build -q --platform linux/amd64 -t $N -f "$F/Dockerfile" . > /dev/null
docker create --platform linux/amd64 --name $N-$$ $N true > /dev/null; docker export $N-$$ -o "$T/tree.tar"
# the files are laid out inside a container, so that they keep their owners
docker run --rm -v "$T:/in:ro" -v "$(dirname "$O"):/out" -e NAME="$(basename "$O")" -e WHO="$(id -u):$(id -g)" alpine:3.20 sh -c '
  apk add -q --no-cache e2fsprogs tar && mkdir /t && tar xf /in/tree.tar -C /t && rm -f /t/.dockerenv && mkdir -p /t/proc /t/sys /t/dev /t/tmp &&
  printf "127.0.0.1 localhost\n" > /t/etc/hosts && m=$(($(du -sm /t | cut -f1) * 5 / 4 + 64)) && rm -f /out/$NAME && truncate -s ${m}M /out/$NAME && mkfs.ext4 -q -F -d /t /out/$NAME && chown $WHO /out/$NAME'
ls -l "$O"
