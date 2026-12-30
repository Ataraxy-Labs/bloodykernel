#!/usr/bin/env python3
"""machine.py [options] [PROGRAM ARGS]   starts one machine and runs PROGRAM in it (/bin/sh when there is none).

  --kernel FILE   the kernel (out/bloodykernel, or the one in this release); a Linux kernel for Firecracker (vmlinux) works too, with --linux
  --linux         FILE is a Linux kernel: it gets the words Firecracker recommends for it
  --disk FILE     an ext4 disk made by tools/disk.sh (out/tests.ext4, or shell.ext4 in a release). It is only read; the machine writes to memory
  --words "..."   more words for the kernel's command line
  --cpus N  --mem MB    2 and 1024
  --qemu          QEMU instead of Firecracker. Without /dev/kvm the processor is emulated: slow, and good enough for a first look
  --print         only show the command

Firecracker is looked for on the PATH, or where FIRECRACKER says. Words of PROGRAM cannot contain spaces."""
import argparse, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KERNEL, DISK = (HERE + '/out/bloodykernel', HERE + '/out/tests.ext4') if os.path.isdir(HERE + '/kernel') else (HERE + '/bloodykernel', HERE + '/shell.ext4') # the source, or a release
# https://github.com/firecracker-microvm/firecracker/blob/main/docs/prod-host-setup.md: do not look for a keyboard and a mouse that are not there
LINUX = 'i8042.noaux i8042.nomux i8042.nopnp i8042.dumbkbd nomodule tsc=reliable no_timer_check random.trust_cpu=on'

def words(program, linux, more=''):
    "the kernel's command line: the same for both, but for what only Linux needs"
    w = ['console=ttyS0', 'reboot=k', 'panic=1', 'pci=off', 'quiet'] + (LINUX.split() if linux else []) + more.split() + ['root=/dev/vda', 'ro', 'init=/sbin/start', '--', *program]
    if any(c.isspace() for x in program for c in x): sys.exit('machine.py: a word of the program contains a space')
    return ' '.join(w)

def command(program, kernel, disk, linux=False, cpus=2, mem=1024, qemu=False, folder='.', more='', second=None):
    "the command that starts such a machine; `folder` gets its description. `second`: a disk that is written to"
    if qemu and linux: sys.exit('machine.py: --linux works with Firecracker only') # QEMU writes where its devices are behind the --, where Linux does not look
    kernel, disk = os.path.abspath(kernel), os.path.abspath(disk)
    for f in (kernel, disk):
        if not os.path.exists(f): sys.exit(f'machine.py: {f} is not there')
    if qemu:
        return ['qemu-system-x86_64', '-M', 'microvm,rtc=on,isa-serial=on,acpi=off', *(['-accel', 'kvm', '-cpu', 'host'] if os.access('/dev/kvm', os.W_OK) else ['-accel', 'tcg', '-cpu', 'max']),
                '-smp', str(cpus), '-m', str(mem), '-nographic', '-nodefaults', '-no-user-config', '-no-reboot', '-serial', 'stdio', '-global', 'virtio-mmio.force-legacy=false',
                '-drive', f'id=r,file={disk},format=raw,if=none,readonly=on', '-device', 'virtio-blk-device,drive=r', *(['-drive', f'id=s,file={second},format=raw,if=none', '-device', 'virtio-blk-device,drive=s'] if second else []), '-kernel', kernel, '-append', words(program, linux, more)]
    fc = os.environ.get('FIRECRACKER') or shutil.which('firecracker') or sys.exit('machine.py: firecracker is not on the PATH: https://github.com/firecracker-microvm/firecracker/releases')
    if not os.access('/dev/kvm', os.R_OK | os.W_OK): sys.exit('machine.py: /dev/kvm is missing, or this user may not use it')
    f = os.path.join(folder, 'machine.json')
    with open(f, 'w') as o:
        json.dump({'boot-source': {'kernel_image_path': kernel, 'boot_args': words(program, linux, more)}, 'machine-config': {'vcpu_count': cpus, 'mem_size_mib': mem},
                   'drives': [{'drive_id': 'root', 'path_on_host': disk, 'is_root_device': True, 'is_read_only': True}] + ([{'drive_id': 'second', 'path_on_host': second, 'is_root_device': False, 'is_read_only': False}] if second else [])}, o)
    return [fc, '--no-api', '--config-file', f]

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, usage=argparse.SUPPRESS)
    a.add_argument('--kernel', default=KERNEL); a.add_argument('--linux', action='store_true'); a.add_argument('--disk', default=DISK)
    a.add_argument('--words', default=''); a.add_argument('--cpus', type=int, default=2); a.add_argument('--mem', type=int, default=1024); a.add_argument('--qemu', action='store_true'); a.add_argument('--print', action='store_true')
    a.add_argument('program', nargs=argparse.REMAINDER); o = a.parse_args(); p = [x for i, x in enumerate(o.program) if i or x != '--'] or ['/bin/sh']
    with tempfile.TemporaryDirectory() as t:
        c = command(p, o.kernel, o.disk, o.linux, o.cpus, o.mem, o.qemu, t, o.words)
        if o.print: print(' '.join(c)); return
        sys.exit(subprocess.run(c).returncode)
if __name__ == '__main__': main()
