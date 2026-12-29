#!/bin/sh
# guest.sh NAME   inside the machine: one program of tests/programs. The disk is only read, so the folders it writes to are laid in memory
mount -t tmpfs var /var; mkdir -p /var/tmp /var/log; chmod 1777 /var/tmp; mount -t tmpfs w /w
[ "$1" = refuse ] && exec python3 /p/fewer.py /p/refuse.py
exec python3 "/p/$1.py"
