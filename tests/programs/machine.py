# memory as it is counted, the processors in /sys, and no name twice in a folder of /proc
import os,glob,mmap
def mem(): return {l.split(':')[0]:int(l.split()[1]) for l in open('/proc/meminfo')}
# others use the shared Linux too, so each has some tries
def tries(f):
    for _ in range(8):
        if f(): return True
    return False
def memory():
    a=mem(); m=mmap.mmap(-1,64<<20,flags=0x22); m.write(b'x'*(64<<20)); b=mem(); m.close(); c=mem()
    return b['AnonPages']-a['AnonPages']>50000 and b['Committed_AS']-a['Committed_AS']>50000 and b['AnonPages']-c['AnonPages']>50000
def files():
    a=mem(); f=open('/tmp/machine.x','wb'); f.write(b'y'*(32<<20)); f.close(); d=mem(); os.unlink('/tmp/machine.x')
    return d['Cached']-a['Cached']>25000 and d['MemTotal']==a['MemTotal'] and d['MemAvailable']<=d['MemTotal']
print('64 MB of a program', tries(memory)); print('32 MB of a file', tries(files)); a=mem()
want='MemTotal MemFree MemAvailable Buffers Cached SwapCached Active Inactive Active(anon) Inactive(anon) Active(file) Inactive(file) Unevictable Mlocked SwapTotal SwapFree Dirty Writeback AnonPages Mapped Shmem KReclaimable Slab SReclaimable SUnreclaim CommitLimit Committed_AS AnonHugePages'.split()
print('missing', [x for x in want if x not in a]); print(open('/proc/meminfo').readline()[:10], len(open('/proc/meminfo').readline()))
v=dict(l.split() for l in open('/proc/vmstat')); print([k for k in ('nr_free_pages','nr_anon_pages','nr_file_pages','nr_shmem','nr_mlock','pgfault','pswpin') if k not in v])
C='/sys/devices/system/cpu/'; n=os.sysconf('SC_NPROCESSORS_CONF'); r=lambda x: open(x).read()
al='0' if n==1 else f'0-{n-1}'
print('cpus', r(C+'possible')==r(C+'present')==r(C+'online')==al+'\n', repr(r(C+'offline')), len(glob.glob(C+'cpu[0-9]*'))==n, sorted(x for x in os.listdir('/sys/devices/system') if x=='cpu'))
print('topology', r(C+'cpu0/topology/core_id'), r(C+'cpu0/topology/thread_siblings_list'), os.path.isdir(C+'cpu0'), os.path.exists(C+f'cpu{n}'), os.path.exists(C+'cpux'), os.path.exists(C+'cpu00'))
for x in ('address_bits','cpu_byteorder','fscaps'): print(x, r('/sys/kernel/'+x).strip(), oct(os.stat('/sys/kernel/'+x).st_mode))
print('kernel' in os.listdir('/sys'), 'devices' in os.listdir('/sys'), os.path.exists('/sys/kernel/nothing'))
for x in ('/proc/sys/kernel','/proc/sys/fs','/proc/self','/proc'): l=os.listdir(x); print(x, len(l)==len(set(l)))
try: open('/sys/kernel/fscaps','w'); print('opened')
except OSError as e: print(e.errno)
