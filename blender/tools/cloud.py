"""Render on a cloud GPU box (AWS EC2), then throw it away.

    python3 blender/tools/cloud.py launch    --region us-east-2 [--type g6e.12xlarge]
    python3 blender/tools/cloud.py setup     --region us-east-2      # Blender 5.3 + CC0 assets on the box
    python3 blender/tools/cloud.py push      --region us-east-2      # code + TOML (no .git, no secrets, no outputs)
    python3 blender/tools/cloud.py run       --region us-east-2 -- ./blender/run.sh blender/render.py -- --room living
    python3 blender/tools/cloud.py pull      --region us-east-2      # out/ (renders, top views, line renders) back here
    python3 blender/tools/cloud.py terminate --region us-east-2
    python3 blender/tools/cloud.py status    --region us-east-2

Credentials come only from the standard AWS environment (AWS_ACCESS_KEY_ID ...);
this script never reads, prints or stores them. The box is tagged
Name=4bhk-render, has a 200 GB disk, allows SSH only from this machine's public
IP, and powers itself off (= terminates) after --max-hours as a cost guard.
The same Blender (5.3.0) renders there as here; blender/lib/common.py picks
OptiX on NVIDIA and Metal on the Mac.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import shlex
import subprocess
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
NAME = "4bhk-render"
AMI_GPU = "/aws/service/deeplearning/ami/x86_64/base-oss-nvidia-driver-gpu-ubuntu-22.04/latest/ami-id"
AMI_CPU = "/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
# download.blender.org (Cloudflare) refuses cloud IPs, so the box uses an official mirror and checks
# the archive against the SHA-256 that download.blender.org publishes (blender-5.3.0.sha256).
BLENDER_URL = "https://mirrors.ocf.berkeley.edu/blender/release/Blender5.3/blender-5.3.0-linux-x64.tar.xz"
BLENDER_SHA256 = "dacb8264197a3f7fda6001285a5a506fc97ee943881261c2c3bd63c882f22e05"
REMOTE = "house"                       # ~/house on the box
USER = "ubuntu"
PUSH_EXCLUDE = [".git", ".venv", ".wrangler", "node_modules", "out/blend", "out/renders", "out/film", "out/export",
                "assets/textures", "assets/models", "*.csv", "*.pem", ".DS_Store", "__pycache__", "site", "web",
                ".claude"]


def aws(region, *args, check=True):
    cmd = ["aws", "--region", region, "--output", "json", *args]
    r = subprocess.run(cmd, capture_output=True, text=True, env={**os.environ, "AWS_PAGER": ""})
    if check and r.returncode:
        sys.exit(f"aws {' '.join(args[:2])} failed: {r.stderr.strip()}")
    return json.loads(r.stdout) if r.stdout.strip() else {}


def key_path(region):
    return pathlib.Path.home() / ".ssh" / f"{NAME}-{region}.pem"


def instance(region):
    d = aws(region, "ec2", "describe-instances", "--filters", f"Name=tag:Name,Values={NAME}",
            "Name=instance-state-name,Values=pending,running,stopping,stopped")
    for res in d.get("Reservations", []):
        for i in res["Instances"]:
            return i
    return None


def ssh_base(region, ip):
    return ["ssh", "-i", str(key_path(region)), "-o", "StrictHostKeyChecking=accept-new", "-o", "ServerAliveInterval=30",
            "-o", f"UserKnownHostsFile={pathlib.Path.home() / '.ssh' / f'known_hosts_{NAME}'}", f"{USER}@{ip}"]


def ssh(region, ip, command, check=True):
    r = subprocess.run(ssh_base(region, ip) + [command])
    if check and r.returncode:
        sys.exit(f"remote command failed ({r.returncode}): {command[:120]}")
    return r.returncode


def rsync(region, src, dst, excludes=()):
    e = f"ssh -i {shlex.quote(str(key_path(region)))} -o StrictHostKeyChecking=accept-new " \
        f"-o UserKnownHostsFile={shlex.quote(str(pathlib.Path.home() / '.ssh' / f'known_hosts_{NAME}'))}"
    cmd = ["rsync", "-az", "--info=stats1" if sys.platform != "darwin" else "--stats", "-e", e]
    for x in excludes:
        cmd += ["--exclude", x]
    subprocess.run(cmd + [src, dst], check=True)


def launch(a):
    if instance(a.region):
        sys.exit("a 4bhk-render instance already exists; use status / terminate")
    kp = key_path(a.region)
    if not kp.exists():
        k = aws(a.region, "ec2", "create-key-pair", "--key-name", f"{NAME}-{a.region}", "--key-type", "ed25519",
                "--query", "KeyMaterial")
        kp.parent.mkdir(exist_ok=True)
        kp.write_text(k if isinstance(k, str) else k["KeyMaterial"])
        kp.chmod(0o600)
    my_ip = urllib.request.urlopen("https://checkip.amazonaws.com", timeout=20).read().decode().strip()
    sgs = aws(a.region, "ec2", "describe-security-groups", "--filters", f"Name=group-name,Values={NAME}-ssh")["SecurityGroups"]
    if sgs:
        sg = sgs[0]["GroupId"]
    else:
        sg = aws(a.region, "ec2", "create-security-group", "--group-name", f"{NAME}-ssh",
                 "--description", "SSH from the owner machine only")["GroupId"]
    aws(a.region, "ec2", "authorize-security-group-ingress", "--group-id", sg, "--protocol", "tcp", "--port", "22",
        "--cidr", f"{my_ip}/32", check=False)
    gpu = a.type.split(".")[0][0] in "gp"                 # g*/p* families have NVIDIA GPUs
    ami = aws(a.region, "ssm", "get-parameter", "--name", AMI_GPU if gpu else AMI_CPU)["Parameter"]["Value"]
    guard = f"#!/bin/bash\nshutdown -h +{int(a.max_hours * 60)} 'cost guard: 4bhk-render powers off'\n"
    d = aws(a.region, "ec2", "run-instances", "--image-id", ami, "--instance-type", a.type, "--key-name", f"{NAME}-{a.region}",
            "--security-group-ids", sg, "--instance-initiated-shutdown-behavior", "terminate",
            "--block-device-mappings", json.dumps([{"DeviceName": "/dev/sda1",
                                                     "Ebs": {"VolumeSize": 200, "VolumeType": "gp3", "DeleteOnTermination": True}}]),
            "--tag-specifications", json.dumps([{"ResourceType": "instance", "Tags": [{"Key": "Name", "Value": NAME}]}]),
            "--user-data", guard)
    iid = d["Instances"][0]["InstanceId"]
    print(f"launched {iid} ({a.type}, {ami}); waiting for it to run ...")
    subprocess.run(["aws", "--region", a.region, "ec2", "wait", "instance-running", "--instance-ids", iid], check=True)
    i = instance(a.region)
    print(f"running: {iid} at {i.get('PublicIpAddress')}  (powers off by itself after {a.max_hours} h)")


def need(a):
    i = instance(a.region)
    if not i or i["State"]["Name"] != "running":
        sys.exit("no running 4bhk-render instance")
    return i["PublicIpAddress"]


def setup(a):
    ip = need(a)
    for _ in range(30):
        if subprocess.run(ssh_base(a.region, ip) + ["true"], capture_output=True).returncode == 0:
            break
        time.sleep(10)
    ssh(a.region, ip, " && ".join([
        "sudo apt-get update -qq",
        "sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq zsh rsync libxi6 libxkbcommon0 libsm6 libxext6 "
        "libxrender1 libgl1 libegl1 libxfixes3 libxxf86vm1 libxkbcommon-x11-0 > /dev/null",
        f"test -x /opt/blender/blender || (curl -sfL -o /tmp/blender.tar.xz {BLENDER_URL} && "
        f"echo '{BLENDER_SHA256}  /tmp/blender.tar.xz' | sha256sum -c - && sudo tar -xJf /tmp/blender.tar.xz -C /opt && "
        f"sudo mv /opt/blender-5.3.0-linux-x64 /opt/blender && rm /tmp/blender.tar.xz)",
        "/opt/blender/blender --version | head -1",
        "(nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader 2>/dev/null || echo \"CPU only: $(nproc) cores\")",
        f"mkdir -p ~/{REMOTE}",
    ]))
    push(a)
    ssh(a.region, ip, f"cd ~/{REMOTE} && python3 assets/fetch.py | tail -3")


def push(a):
    ip = need(a)
    rsync(a.region, f"{ROOT}/", f"{USER}@{ip}:{REMOTE}/", PUSH_EXCLUDE)


def run(a):
    ip = need(a)
    cmd = " ".join(shlex.quote(c) for c in a.cmd)
    sys.exit(ssh(a.region, ip, f"mkdir -p ~/{REMOTE} && cd ~/{REMOTE} && BLENDER=/opt/blender/blender {cmd}", check=False))


def pull(a):
    ip = need(a)
    (ROOT / "out").mkdir(parents=True, exist_ok=True)
    # only what the box makes: renders, top views, drawing line renders (never pairs or checks made here);
    # --update: a newer file on this machine is never overwritten
    inc = ["--include", "renders/***", "--include", "topview_*", "--include", "drawings/", "--include", "drawings/elev/***",
           "--include", "drawings/model.json", "--exclude", "*"]
    e = f"ssh -i {shlex.quote(str(key_path(a.region)))} -o StrictHostKeyChecking=accept-new " \
        f"-o UserKnownHostsFile={shlex.quote(str(pathlib.Path.home() / '.ssh' / f'known_hosts_{NAME}'))}"
    subprocess.run(["rsync", "-az", "--update", "-e", e, *inc, f"{USER}@{ip}:{REMOTE}/out/", f"{ROOT}/out/"], check=True)


def terminate(a):
    i = instance(a.region)
    if not i:
        print("nothing to terminate")
        return
    aws(a.region, "ec2", "terminate-instances", "--instance-ids", i["InstanceId"])
    subprocess.run(["aws", "--region", a.region, "ec2", "wait", "instance-terminated", "--instance-ids", i["InstanceId"]],
                   check=True)
    print(f"terminated {i['InstanceId']}")


def extend(a):
    """Reset the power-off guard to --max-hours from now."""
    ip = need(a)
    ssh(a.region, ip, f"sudo shutdown -c; sudo shutdown -h +{int(a.max_hours * 60)} 'cost guard' && echo guard reset to {a.max_hours} h")


def status(a):
    i = instance(a.region)
    q = aws(a.region, "service-quotas", "get-service-quota", "--service-code", "ec2", "--quota-code", "L-DB2E81BA")
    print(f"GPU quota (G and VT, vCPU) in {a.region}: {q['Quota']['Value']}")
    if i:
        print(f"{i['InstanceId']} {i['InstanceType']} {i['State']['Name']} {i.get('PublicIpAddress')} since {i['LaunchTime']}")
    else:
        print("no 4bhk-render instance")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["launch", "setup", "push", "run", "pull", "terminate", "status", "extend"])
    ap.add_argument("--region", required=True)
    ap.add_argument("--type", default="g6e.12xlarge")
    ap.add_argument("--max-hours", type=float, default=4.0)
    argv = sys.argv[1:]
    rest = []
    if "--" in argv:                         # everything after "--" is the remote command
        i = argv.index("--")
        argv, rest = argv[:i], argv[i + 1:]
    a = ap.parse_args(argv)
    a.cmd = rest
    globals()[a.action](a)


if __name__ == "__main__":
    main()
