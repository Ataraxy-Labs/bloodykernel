# a closed descriptor leaves epoll at once, also when its number is used again
import os, select
e = select.epoll(); out = []
for i in range(40):
    r, w = os.pipe(); e.register(r, 1)
    if i % 3 == 0: os.write(w, b'x'); out.append(len(e.poll(0)))
    if i % 4 == 1: d = os.dup(r); os.close(r); os.write(w, b'x'); out.append(len(e.poll(0))); os.close(d); out.append(len(e.poll(0)))
    else: os.close(r)
    os.close(w)
print(out, e.poll(0))
