"""known.py: things everybody does in a shell, timed. The project is a copy of Python's own library, put into git here.
Prints KNOWN <ms, middle of N> <name>, and a sum of all answers, which must be the same on every kernel."""
import glob, hashlib, os, shutil, subprocess, sys, sysconfig, time
E = {'PATH': os.environ.get('PATH', '') + ':/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin', 'HOME': '/tmp/h', 'LC_ALL': 'C', 'TZ': 'UTC', 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_PAGER': 'cat',
     **{f'GIT_{w}_{k}': v for w in ('AUTHOR', 'COMMITTER') for k, v in (('NAME', 'a'), ('EMAIL', 'a@example.com'), ('DATE', '1700000000 +0000'))}}
os.makedirs('/tmp/h', exist_ok=True); W = '/tmp/k'; shutil.rmtree(W, ignore_errors=True); os.makedirs(W); os.chdir(W); H = hashlib.sha256()
def sh(c, say=False):
    p = subprocess.run(['/bin/sh', '-c', c], env=E, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if p.returncode: print('KNOWN-BAD', p.returncode, c[:80], p.stdout[-200:], flush=True)
    return p.stdout
shutil.copytree(sysconfig.get_paths()['stdlib'], W + '/project', symlinks=False, ignore=shutil.ignore_patterns('site-packages', 'dist-packages', '__pycache__', 'config-*', '*.so', '*.a'), ignore_dangling_symlinks=True)
n = sum(len(f) for _, _, f in os.walk('project')); sh('cd project && git init -q && git add . && git commit -q -m first && for i in 1 2 3 4 5; do echo "# $i" >> os.py; git commit -q -a -m "note $i"; done; echo "# new" >> json/__init__.py')
sh('tar czf project.tgz project'); print('KNOWN-FILES', n, flush=True)
def row(name, c, times=9, before=None, div=1, answer=True):
    v = []
    for i in range(times + 1):
        if before: sh(before)
        t = time.perf_counter(); o = sh(c); v.append((time.perf_counter() - t) * 1000)
    if answer: H.update(name.encode() + o)
    v = sorted(v[1:]); print(f'KNOWN {v[len(v) // 2] / div:.2f} {name}', flush=True)
row('start a small program', 'i=0; while [ $i -lt 100 ]; do /bin/true; i=$((i+1)); done', div=100)
row('start Python', 'python3 -c pass')
row('run a Python script that reads JSON', "python3 -c 'import json; print(len(json.dumps(json.loads(\"[1,2,3]\"))))'")
if sh('command -v node || true'): row('start Node', 'node -e 0')
row('ls -la', 'ls -la project | wc -l')
row('search a project with grep', "grep -rn 'def main' project --include=*.py | sort | wc -l")
row('find files by name', "find project -name '*.py' | wc -l")
row('git status', 'cd project && git status --short')
row('git diff', 'cd project && git diff')
row('git log', 'cd project && git log --oneline')
row('git commit', 'cd c && echo x >> os.py && git commit -q -a -m more', 7, 'rm -rf c && cp -r project c', answer=False)
row('git clone', 'git clone -q project d && ls d | wc -l', 7, 'rm -rf d')
row('copy a project', 'cp -r project e', 7, 'rm -rf e')
row('delete a project', 'rm -rf e', 7, 'cp -r project e')
row('unpack a project', 'tar xzf project.tgz -C f', 7, 'rm -rf f; mkdir f')
row('edit a file with sed', "cp project/os.py g.py && sed -i 's/import/IMPORT/' g.py && grep -c IMPORT g.py")
row('save 1,000 rows in SQLite', """python3 -c "
import sqlite3,os
try: os.unlink('q.db')
except OSError: pass
d=sqlite3.connect('q.db',isolation_level=None); d.execute('create table t(a,b)')
for i in range(1000): d.execute('insert into t values(?,?)',(i,'x'))
print(d.execute('select count(*) from t').fetchone())" """, 5)
b = sorted(glob.glob('/usr/lib/postgresql/*/bin'))
if b:
    E['PATH'] = b[-1] + ':' + E['PATH']; sh('initdb -D pg -A trust -U a > /dev/null && pg_ctl -D pg -o "-k /tmp -h \'\'" -l pg.log -w start > /dev/null')
    row('ask Postgres once', "psql -h /tmp -U a -d postgres -Atc 'select 1'"); sh("psql -h /tmp -U a -d postgres -c 'create table t(a int primary key, b text)'")
    open('i.sql', 'w').write(''.join(f"insert into t values({i},'x') on conflict (a) do update set b='y';\n" for i in range(1000)))
    row('save 1,000 rows in Postgres', "psql -h /tmp -U a -d postgres -q -f i.sql && psql -h /tmp -U a -d postgres -Atc 'select count(*) from t'", 5); sh('pg_ctl -D pg -m fast stop > /dev/null')
print('KNOWN-ANSWERS', H.hexdigest()[:12], flush=True)
