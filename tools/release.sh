#!/bin/sh
# release.sh VERSION   puts what people download into out/release: the kernel, an archive with the tools, and SHA256SUMS. Run kernel/build.sh first; needs python3, and the same blood on the PATH, for the notices of what its library contains
set -e; cd "$(dirname "$0")/.."; V=${1:?"release.sh: which version? For example v0.1.0"}; R=out/release
[ -f out/bloodykernel ] || { echo "release.sh: out/bloodykernel is missing. Run kernel/build.sh first"; exit 1; }
new=$(find kernel -type f -newer out/bloodykernel | head -1); [ -z "$new" ] || { echo "release.sh: $new is newer than out/bloodykernel. Run kernel/build.sh again"; exit 1; }
B=$(python3 -c 'import os, shutil; print(os.path.dirname(os.path.realpath(shutil.which("blood") or "/none/blood")))')
for f in THIRD-PARTY-NOTICES.md UNICODE-LICENSE.txt; do [ -f "$B/$f" ] || { echo "release.sh: $f of Blood's release is not beside the blood on the PATH"; exit 1; }; done
rm -rf $R; mkdir -p $R; cp out/bloodykernel $R/; chmod 755 $R/bloodykernel
python3 - "$V" $R "$B" <<'P'
import gzip, hashlib, io, os, sys, tarfile
v, r, blood = sys.argv[1:]; name = f'bloodykernel-{v}-x86_64'
readme = f'''Bloody Kernel {v}, for x86-64 (Intel Haswell, AMD Zen or newer). Early: do not use it as a wall between users.
It is an ordinary kernel file for Firecracker: point kernel_image_path at `bloodykernel`.
To try it you need /dev/kvm, Firecracker on the PATH, Python 3, and Docker for the disk (without it: sudo tools/disk.sh ...):
    tools/disk.sh tools/shell shell.ext4 && python3 tools/machine.py
More: https://github.com/Ataraxy-Labs/bloodykernel. License: MIT (LICENSE, THIRD-PARTY.md, licenses).
'''
files = [('bloodykernel', 'out/bloodykernel', 0o755), *((f, f, 0o755) for f in ('tools/machine.py', 'tools/start', 'tools/disk.sh')), ('tools/shell/Dockerfile',) * 2 + (0o644,), *((f, f, 0o644) for f in ('LICENSE', 'THIRD-PARTY.md')),
         *((f'licenses/blood-{f}', f'{blood}/{f}', 0o644) for f in ('THIRD-PARTY-NOTICES.md', 'UNICODE-LICENSE.txt'))]
out = io.BytesIO() # owners and times are left out, so that the same files give the same archive
with tarfile.open(fileobj=out, mode='w', format=tarfile.USTAR_FORMAT) as t:
    for to, data, mode in [('README', readme.encode(), 0o644), *((to, open(f, 'rb').read(), mode) for to, f, mode in files)]:
        i = tarfile.TarInfo(f'{name}/{to}'); i.size = len(data); i.mode = mode; i.mtime = 1767225600; t.addfile(i, io.BytesIO(data))
open(f'{r}/{name}.tar.gz', 'wb').write(gzip.compress(out.getvalue(), 9, mtime=0))
open(f'{r}/SHA256SUMS', 'w').write(''.join(f"{hashlib.sha256(open(f'{r}/{f}', 'rb').read()).hexdigest()}  {f}\n" for f in ('bloodykernel', f'{name}.tar.gz')))
P
ls -l $R; cat $R/SHA256SUMS
