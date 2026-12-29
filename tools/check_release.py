#!/usr/bin/env python3
"""check_release.py VERSION [PART...]   checks a release the way a stranger gets it: everything is downloaded from the public addresses, nothing is taken from this folder.

  use        the block "From nothing to a shell" of the README of that version, word for word (its apt-get line only if a tool is missing)
  archive    the checksums, then the unpacked archive: its disk, and tools/machine.py with it
  programs   the programs of tests/, compared with what Linux printed
  benchdisk  the disk for bench/run.py
  bench      bench/run.py against Firecracker's Linux 6.1, one round. It measures, so it runs last and alone

Without PART: all of them, about 10 minutes. Run it in an empty folder on x86-64 Linux with /dev/kvm, as root or with sudo that does not ask, and with 3 GB free."""
import concurrent.futures, glob, os, re, shutil, subprocess, sys, threading, time
if len(sys.argv) < 2 or sys.argv[1].startswith('-'): sys.exit(__doc__)
V, PARTS = sys.argv[1], sys.argv[2:] or ['use', 'archive', 'programs', 'benchdisk', 'bench']; W = os.getcwd(); R = 'https://github.com/Ataraxy-Labs/bloodykernel'; begin = time.time()
ENV = {**os.environ, 'PATH': f'{W}/bin:' + os.environ['PATH']}; SUDO = [] if os.getuid() == 0 else ['sudo', f'PATH={ENV["PATH"]}']; once = threading.Lock()

def sh(c, cwd=W, limit=300, ok=True):
    p = subprocess.run(c, cwd=cwd, env=ENV, shell=isinstance(c, str), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=limit); o = p.stdout.decode(errors='replace')
    if ok and p.returncode: raise Exception(f'{c} ended with {p.returncode}:\n{o[-1500:]}')
    return o
def source():
    with once:
        if not os.path.exists(W + '/source'): sh(f'git clone -q --depth 1 --branch {V} {R} source.new && mkdir -p source.new/out && curl -fsSLo source.new/out/bloodykernel {R}/releases/download/{V}/bloodykernel && mv source.new source')
    return W + '/source'
def firecracker():
    with once:
        if not shutil.which('firecracker', path=ENV['PATH']):
            u = re.search(r'https://\S*/firecracker-v[\d.]+-x86_64\.tgz', open(W + '/source/README.md').read())[0]; os.makedirs(W + '/fc', exist_ok=True); os.makedirs(W + '/bin', exist_ok=True)
            sh(f'curl -fsSL {u} | tar xz --strip-components=1 -C fc'); os.symlink(glob.glob(W + '/fc/firecracker-v*-x86_64')[0], W + '/bin/firecracker')
def talk(c, cwd, prompt, says, limit):
    "starts c, types each line once the prompt has come back, and gives everything it said"
    p = subprocess.Popen(c, cwd=cwd, env=ENV, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True); o = b''; said = 0; seen = 0
    t = threading.Timer(limit, lambda: subprocess.run([*SUDO, 'kill', '-9', f'-{p.pid}'])); t.start()
    while b := os.read(p.stdout.fileno(), 65536):
        o += b
        if said < len(says) and (i := o.find(prompt, seen)) >= 0: seen = len(o); p.stdin.write(says[said].encode() + b'\n'); p.stdin.flush(); said += 1
    p.wait(); t.cancel(); return re.sub(r'\x1b\[[?\d;]*[a-zA-Z]', '', o.decode(errors='replace')).replace('\r', '')
def must(o, *w):
    for x in w:
        if not re.search(x, o, re.M): raise Exception(f'"{x}" is missing in:\n{o[-1500:]}')

def use():
    s = next(b for b in re.findall(r'```sh\n(.*?)```', open(source() + '/README.md').read(), re.S) if '--config-file' in b); os.makedirs(W + '/use')
    if all(shutil.which(t) for t in ('curl', 'unsquashfs', 'mkfs.ext4')): s = re.sub(r'^sudo apt-get .*\n', '', s, flags=re.M)
    open(W + '/use/block.sh', 'w').write('set -e\n' + s); o = talk(['bash', 'block.sh'], W + '/use', b'# ', ['uname -a', 'echo hello > /root/x; cat /root/x', 'exit'], 240)
    sh([*SUDO, 'rm', '-rf', W + '/use']); must(o, r'^Linux .*Blood', r'^hello$'); return 'the README gives a shell; ' + re.search(r'^Linux .*', o, re.M)[0][:60]
def archive():
    n = f'bloodykernel-{V}-x86_64'; os.makedirs(W + '/archive'); d = W + '/archive'
    for f in ('SHA256SUMS', 'bloodykernel', n + '.tar.gz'): sh(f'curl -fsSLO {R}/releases/download/{V}/{f}', d)
    sh(f'sha256sum -c SHA256SUMS && tar xzf {n}.tar.gz && cmp bloodykernel {n}/bloodykernel', d); source(); firecracker(); d += '/' + n
    sh([*SUDO, 'tools/disk.sh', 'tools/shell', 'shell.ext4'], d); o = talk([*SUDO, 'python3', 'tools/machine.py'], d, b'# ', ['uname -a', 'python3 -c "print(6*7)"', 'exit'], 60)
    must(o, 'MACHINE-STARTS', r'^Linux .*Blood', r'^42$', 'MACHINE-ENDS 0'); return 'the sums are right, and tools/machine.py gives a shell'
def programs():
    s = source(); firecracker(); sh([*SUDO, 'tools/disk.sh', 'tests', 'out/tests.ext4'], s); o = sh([*SUDO, 'python3', 'tests/run.py', '--at-once', '3', '--limit', '90'], s, 480, ok=False)
    open(W + '/programs.txt', 'w').write(o); must(o, r'programs print exactly'); cut = re.findall(r'^(\S+) .*, did not end$', o, re.M)
    if cut: raise Exception('did not end: ' + ' '.join(cut))
    return o.strip().split('\n')[-1] + '. Every line that differs is in programs.txt'
def benchdisk(): sh([*SUDO, 'tools/disk.sh', 'bench', 'out/bench.ext4'], source()); return 'made'
def bench():
    s = source(); firecracker(); u = re.search(r'https://\S*vmlinux-\S+', open(s + '/bench/README.md').read())[0]
    if not os.path.exists(W + '/vmlinux'): sh(f'curl -fsSo vmlinux {u}')
    if not os.path.exists(s + '/out/bench.ext4'): benchdisk()
    o = sh([*SUDO, 'python3', 'bench/run.py', '--linux', W + '/vmlinux', '--rounds', '1', '--starts', '7'], s, 240, ok=False); open(W + '/bench.txt', 'w').write(o); must(o, 'all gave the same answers'); return '\n' + o[o.index('\n\n') + 2:]

bad = 0
def run(name):
    b = time.time()
    try: r, x = 'WORKS ', globals()[name]()
    except Exception as e: r, x = 'BROKEN', str(e)
    print(f'{r} {name} ({time.time() - b:.0f} s): {x}', flush=True); return r != 'WORKS '
with concurrent.futures.ThreadPoolExecutor(4) as t: bad += sum(t.map(run, [p for p in PARTS if p != 'bench']))
if 'bench' in PARTS: bad += run('bench')
print(f'{V}: {"everything works" if not bad else f"{bad} of {len(PARTS)} parts are broken"}, {time.time() - begin:.0f} s'); sys.exit(1 if bad else 0)
