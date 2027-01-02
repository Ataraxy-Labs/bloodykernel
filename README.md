<p align="center"><a href="https://bloodykernel.useland.dev"><img src=".github/banner.jpg" alt="Bloody Kernel: a Linux-compatible kernel, written from scratch in Blood, for agents in the cloud"></a></p>

<p align="center"><a href="https://bloodykernel.useland.dev">Website</a> · <a href="https://bloodykernel.useland.dev/docs/">Docs</a> · <a href="https://github.com/Ataraxy-Labs/bloodykernel/releases/latest">Download</a></p>

A small kernel for [Firecracker](https://github.com/firecracker-microvm/firecracker) machines that run AI agents. It runs the Linux programs you already have, without changing them. Written from scratch in [Blood](https://blood-lang.org), with no Linux source copied.

## Compared with Linux

<img src=".github/numbers.png" alt="3.2 times faster to start, 3.1 times less memory, 4 times smaller, 1.4 times faster Postgres, 1.3 times faster git">

<details>
<summary>All the numbers</summary>
<br>

| | | Linux 6.1 | Bloody Kernel |
|---|---|---:|---:|
| **3.2x faster** | start a machine | 365 ms | 115 ms |
| **3.1x less memory** | a machine that just started | 65 MB | 21 MB |
| **4x smaller** | the kernel, as loaded into memory | 23 MB | 5.7 MB |
| **1.4x faster** | ask Postgres once | 9.7 ms | 7.1 ms |
| **1.3x faster** | `git status` | 4.9 ms | 3.9 ms |
| **1.3x faster** | `git diff` | 4.3 ms | 3.3 ms |
| **1.3x faster** | edit a file with `sed` | 6.1 ms | 4.7 ms |
| **1.1x faster** | start Python | 31 ms | 29 ms |

</details>

<details>
<summary>Is this fair? And where Linux is faster</summary>
<br>

- Both ran in Firecracker on the same cloud server, with two processors. Linux is the slim 6.1 made for Firecracker, started the way Firecracker recommends.
- Linux also protects against attacks through the processor, such as Spectre. Ours mostly does not, and that protection costs Linux time.
- **Linux is still faster** at copying many files, at saving many rows one by one, and when many programs talk to each other at the same moment.

[Measure it yourself](bench/README.md).

</details>

## Use it

**You already use Firecracker?** Download one file and put it where your Linux kernel was. Your disk has to be ext4, and the server needs an Intel Haswell or AMD Zen processor or a newer one.

```sh
curl -fsSLO https://github.com/Ataraxy-Labs/bloodykernel/releases/download/v0.1.7/bloodykernel
```

```json
"boot-source": { "kernel_image_path": "bloodykernel", "boot_args": "..." }
```

**From nothing to a shell**, on an x86-64 Ubuntu server with `/dev/kvm`:

```sh
mkdir bloody && cd bloody
sudo apt-get install -y curl squashfs-tools e2fsprogs

# the kernel, Firecracker, and an ordinary Ubuntu
curl -fsSLO https://github.com/Ataraxy-Labs/bloodykernel/releases/download/v0.1.7/bloodykernel
curl -fsSL https://github.com/firecracker-microvm/firecracker/releases/download/v1.18.0/firecracker-v1.18.0-x86_64.tgz | tar xz --strip-components=1
curl -fsSLO https://s3.amazonaws.com/spec.ccfc.min/firecracker-ci/v1.15/x86_64/ubuntu-24.04.squashfs
sudo unsquashfs -q -n -d ubuntu ubuntu-24.04.squashfs
truncate -s 1G ubuntu.ext4 && sudo mkfs.ext4 -q -F -d ubuntu ubuntu.ext4

cat > vm.json <<'J'
{
  "boot-source": {
    "kernel_image_path": "bloodykernel",
    "boot_args": "console=ttyS0 reboot=k panic=1 pci=off root=/dev/vda rw init=/bin/bash"
  },
  "drives": [{ "drive_id": "root", "path_on_host": "ubuntu.ext4", "is_root_device": true, "is_read_only": false }],
  "machine-config": { "vcpu_count": 2, "mem_size_mib": 1024 }
}
J
sudo ./firecracker-v1.18.0-x86_64 --no-api --config-file vm.json
```

Type `exit` to end the machine. Two lines about job control at the start are harmless. `/proc` is not mounted yet: `mount -t proc proc /proc`.

## Build it

<details>
<summary>On Ubuntu 24.04, x86-64, with about 4 GB of free memory</summary>
<br>

You need [Blood](https://github.com/anomalyco/blood) 0.0.30, LLVM 22 and Python 3.

```sh
sudo apt-get update && sudo apt-get install -y ca-certificates curl git python3
git clone https://github.com/Ataraxy-Labs/bloodykernel && cd bloodykernel
curl -fsS https://apt.llvm.org/llvm-snapshot.gpg.key | sudo tee /etc/apt/trusted.gpg.d/llvm.asc > /dev/null
echo "deb http://apt.llvm.org/noble/ llvm-toolchain-noble-22 main" | sudo tee /etc/apt/sources.list.d/llvm.list
sudo apt-get update && sudo apt-get install -y clang-22 lld-22 llvm-22
mkdir -p ~/blood && curl -fsSL https://github.com/anomalyco/blood/releases/download/v0.0.30/blood-0.0.30-linux-x86_64.tar.gz | tar xz -C ~/blood
export PATH=~/blood:/usr/lib/llvm-22/bin:$PATH
kernel/build.sh                            # makes out/bloodykernel
```

</details>

## What runs on it

| | |
|---|---|
| **Works** | git, Python, Node, Rust, make, Postgres, Docker, ext4 disks, disk partitions, the network, WireGuard |
| **Missing** | XFS, NFS version 4, IPsec, `ip rule` (`wg-quick` needs it for `AllowedIPs = 0.0.0.0/0`), much of eBPF |
| **Not audited** | nobody outside has reviewed the security of this kernel or the encryption WireGuard uses here |
| **Not planned** | laptops, graphics cards, Wi-Fi, USB |

## Status

**Early.** Nobody outside has reviewed its security, so do not use it as a wall between users, and keep nothing on it that you cannot lose.

Known faults, all being worked on:

- In our hardest test, one program of 14 failed once, in the very first of 36 runs. It has not come back, and we do not know the cause yet.

## Take part

Does a program behave differently than on Linux? [Open an issue](https://github.com/Ataraxy-Labs/bloodykernel/issues) with the smallest command that shows it. More in [CONTRIBUTING](CONTRIBUTING.md), and a map of the source in [docs](docs/README.md).

MIT License. Linux is a trademark of Linus Torvalds, and this project has no connection to him.

## Stars

<a href="https://star-history.com/#Ataraxy-Labs/bloodykernel&Date"><picture><source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=ataraxy-labs%2Fbloodykernel&type=Date&theme=dark"><img src="https://api.star-history.com/svg?repos=ataraxy-labs%2Fbloodykernel&type=Date" alt="Stars of Bloody Kernel over time" width="600"></picture></a>
