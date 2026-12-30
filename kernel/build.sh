#!/bin/sh
# build.sh   builds the kernel: out/bloodykernel, a file that Firecracker and QEMU can start.
# Needs blood 0.0.27, and clang, ld.lld, llvm-strip and llvm-nm of LLVM 22, all on the PATH; python3, gzip and od.
set -e
cd "$(dirname "$0")"; O=../out
for t in blood clang ld.lld llvm-strip llvm-nm python3 gzip od; do command -v $t > /dev/null || { echo "build.sh: $t is missing"; exit 1; }; done
case "$(blood --version)" in "blood 0.0.27 "*) ;; *) echo "build.sh: this source is for blood 0.0.27, and here is $(blood --version). Blood changes a lot between versions, so this may fail";; esac
rm -rf $O/src; mkdir -p $O/src; cp src/*.blood x86/*.blood $O/src/

# 1. the clock functions that every program gets, as a table of bytes; and the list of what this kernel has, for /proc/config.gz
x86/vdso.sh $O/src/vdso.blood
x86/config.sh > $O/config.h

# 2. everything written in Blood
(cd $O/src && BLOOD_CC=${BLOOD_CC:-$(command -v clang)} blood build kern.kmain --target x86_64-unknown-linux-musl --release --lto ${LTO:-full} --emit staticlib -o ../kernel.a)

# 3. the start of the machine, the processor and the devices
C="clang --target=x86_64-unknown-linux-musl"; F="-O2 -ffreestanding -fno-builtin -mno-red-zone -fno-pic -mcmodel=kernel -w"
$C -c x86/boot.S -o $O/boot.o
$C $F -I$O -c x86/machine.c -o $O/machine.o
$C $F -c x86/virtio.c -o $O/virtio.o

# 4. all of it in one file; the .sym file keeps the names of the functions
ld.lld -static -nostdlib --gc-sections -u kmain -T x86/link.ld -o $O/bloodykernel $O/boot.o $O/machine.o $O/virtio.o $O/kernel.a
cp $O/bloodykernel $O/bloodykernel.sym; llvm-strip --strip-debug $O/bloodykernel
ls -l $O/bloodykernel
