#!/bin/bash
# Blender 5.3.1, checked against the published hash.
set -e; cd /root; B=blender-5.3.1-linux-x64
if [ ! -x $B/blender ] || ! command -v rsync >/dev/null; then
  export DEBIAN_FRONTEND=noninteractive; apt-get update -qq
  apt-get install -y -qq xz-utils curl rsync ca-certificates libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libgl1 libegl1 libice6 libgomp1 libglib2.0-0 >/dev/null
  want=32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe   # published by blender.org, identical on five official mirrors
  for m in download.blender.org mirrors.ocf.berkeley.edu/blender mirror.clarkson.edu/blender ftp.nluug.nl/pub/graphics/blender mirrors.dotsrc.org/blender mirrors.aliyun.com/blender; do
    curl -fsSL --retry 2 --connect-timeout 15 -o $B.tar.xz https://$m/release/Blender5.3/$B.tar.xz && echo "$want  $B.tar.xz" | sha256sum -c - && break
  done
  echo "$want  $B.tar.xz" | sha256sum -c --quiet -; tar xf $B.tar.xz
fi
$B/blender -b --version | head -1
ls /usr/lib/x86_64-linux-gnu | grep -q nvoptix || { echo "FAILED: this machine has no OptiX library"; exit 1; }
nvidia-smi --query-gpu=index,name,driver_version,memory.total --format=csv,noheader; echo "$(nproc) cores"; free -g | sed -n 2p; df -h /root | tail -1
