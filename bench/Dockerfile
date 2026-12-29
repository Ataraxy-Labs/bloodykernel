FROM ubuntu:24.04
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends python3 git nodejs postgresql iproute2 kmod > /dev/null && rm -rf /var/lib/apt/lists/*
COPY tools/start /sbin/start
COPY bench/known.py bench/guest.sh /bench/
