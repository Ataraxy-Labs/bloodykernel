#!/bin/sh
# guest.sh   inside the machine: known.py as an ordinary user, because Postgres does not run as root
exec setpriv --reuid 1000 --regid 1000 --clear-groups python3 /bench/known.py
