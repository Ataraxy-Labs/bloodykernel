# What /proc says of one thread is that thread's own, also for the first one, which has its program's number
import os, threading, time
def used(p): x = open(p).read().rsplit(') ', 1)[1].split(); return round((int(x[11]) + int(x[12])) / 100)
def turns(p): return int(open(p).read().split()[0]) / 1e9
def spin(sec):
    e = time.thread_time() + sec
    while time.thread_time() < e: pass
p = os.getpid(); go = threading.Event(); a = threading.Thread(target=spin, args=(3,)); a.start(); a.join(); b = threading.Thread(target=lambda: (spin(1), go.wait())); b.start(); time.sleep(0.2)
while used(f'/proc/{p}/task/{b.native_id}/stat') < 1: time.sleep(0.1)
print('program', used(f'/proc/{p}/stat') >= 4, 'by its own way', used('/proc/self/stat') >= 4)
# its own work is the start of Python, which takes a second on a slow machine; the others' is four
print('first thread', used(f'/proc/{p}/task/{p}/stat') < 3, 'by itself', used('/proc/thread-self/stat') < 3)
print('second thread', used(f'/proc/{p}/task/{b.native_id}/stat'), 'under its own number', used(f'/proc/{b.native_id}/stat') >= 1)
print('schedstat of the first', turns(f'/proc/{p}/task/{p}/schedstat') < 3, turns(f'/proc/{p}/schedstat') < 3, 'of the second', round(turns(f'/proc/{p}/task/{b.native_id}/schedstat')))
n = open(f'/proc/{p}/task/{p}/stat').read().split(); print('name and number', n[0] == str(p), n[1], 'the same file twice', os.stat(f'/proc/{p}/task/{p}/stat').st_ino == os.stat(f'/proc/{p}/task/{p}/stat').st_ino)
go.set(); d = os.open(f'/proc/{p}/task/{p}', 0); print('from its folder', used(f'/proc/self/fd/{d}/stat') < 3, os.readlink(f'/proc/self/fd/{d}') == f'/proc/{p}/task/{p}')
