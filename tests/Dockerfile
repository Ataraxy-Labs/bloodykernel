FROM alpine:3.20
RUN apk add -q --no-cache python3 bash coreutils findutils grep sed gawk iproute2-minimal && python3 -m compileall -q /usr/lib/python3.12 > /dev/null 2>&1 || true
COPY tools/start /sbin/start
COPY tests/programs tests/guest.sh /p/
RUN mkdir -p /w
