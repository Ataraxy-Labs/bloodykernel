#!/bin/sh
# vdso.sh OUT.blood   x86/vdso.c as a table of bytes, with the places that slow_clocks writes over
D=$(dirname "$0"); T=$(mktemp -d); clang --target=x86_64-linux-gnu -O2 -fPIC -ffreestanding -fno-stack-protector -fno-asynchronous-unwind-tables -mno-red-zone -falign-functions=32 -w -c $D/vdso.c -o $T/v.o && ld.lld -shared -Bsymbolic -soname linux-vdso.so.1 --hash-style=both -T $D/vdso.ld -o $T/v.so $T/v.o && llvm-strip $T/v.so && python3 -I - $T/v.so > "$1" <<'P' && rm -r $T
import sys, subprocess
b=open(sys.argv[1],'rb').read(); s={l.split()[2]: int(l.split()[0],16) for l in subprocess.run(['llvm-nm','-D','--defined-only',sys.argv[1]],capture_output=True,text=True,check=True).stdout.splitlines()}
at=lambda n: next(v for k,v in s.items() if k.startswith('__vdso_'+n)); assert len(b)<=0xff0, len(b)
print('/// Made by x86/vdso.sh.\nnamespace kern\n\nconst VDSO_CODE: [u8; %d] = [%s]'%(len(b),', '.join(map(str,b))))
print('const VDSO_CALLS: [(u64, u32); 4] = [%s]'%', '.join('(%d, %d)'%(at(n),k) for n,k in (('clock_gettime',228),('gettimeofday',96),('time',201),('clock_getres',229))))
P
