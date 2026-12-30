"""Verify an installed inventory and optionally its independently pinned release proof."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from private_io import read_bytes
from skill_inventory import inspect_files


def verify_release(folder, key_pin, manifest, version):
    """Bind signed checksums to the exact provenance and installed manifest bytes."""
    folder = Path(folder)
    key = read_bytes(folder / "release-public.pem", 16384)
    if hashlib.sha256(key).hexdigest() != key_pin.lower():
        raise ValueError("Signing key mismatch")
    sums = read_bytes(folder / "SHA256SUMS", 65536)
    signature = read_bytes(folder / "SHA256SUMS.sig", 4096)
    proof = read_bytes(folder / "provenance.json", 65536)
    binary = Path("/usr/bin/openssl")
    if os.name == "nt":
        binary = Path(os.environ["ProgramFiles"]) / "Git/usr/bin/openssl.exe"
    with tempfile.TemporaryDirectory() as temp:
        public = Path(temp) / "public.pem"
        detached = Path(temp) / "signature"
        public.write_bytes(key)
        detached.write_bytes(signature)
        result = subprocess.run([str(binary), "dgst", "-sha256", "-verify", str(public),
                                 "-signature", str(detached)], input=sums, timeout=10,
                                capture_output=True, env={"OPENSSL_CONF": os.devnull})
    if result.returncode:
        raise ValueError("Unverified release")
    names = {}
    for line in sums.decode("ascii").splitlines():
        digest, name = line.split("  ", 1)
        if name in names or not re.fullmatch("[a-f0-9]{64}", digest):
            raise ValueError("Invalid signed checksums")
        names[name] = digest
    if names.get("provenance.json") != hashlib.sha256(proof).hexdigest():
        raise ValueError("Unverified provenance")
    record = json.loads(proof)
    if record["manifest_sha256"] != manifest or record["release"] != version:
        raise ValueError("Wrong installation")


def preflight(root, proof=None, key_pin=None, pin=None):
    from readiness import dependencies, VERSION
    if bool(proof) != bool(key_pin):
        raise ValueError("Both proof and independent key pin are required")
    integrity = inspect_files(root, pin)
    if not integrity["ok"] or dependencies(root):
        raise ValueError("Modified installation or incompatible dependencies")
    if proof:
        verify_release(proof, key_pin, integrity["manifest_sha256"], VERSION)
        return "OFFICIAL"
    return "DEVELOPMENT" if (root / ".git").exists() else "UNVERIFIED"


def isolate():
    """Linux-only, process-wide, inherited kernel filter. Never fall back to hooks."""
    if not sys.platform.startswith("linux") or not sys.flags.isolated or os.geteuid() == 0:
        raise ValueError("Strict mode requires isolated, unprivileged Linux")
    import ctypes
    import errno
    import stat

    status = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines()
                  if ":" in line)
    if any(int(status[name].strip(), 16) for name in ("CapEff", "CapPrm", "CapAmb")):
        raise ValueError("Unexpected capabilities")
    for name in os.listdir("/proc/self/fd"):
        try:
            mode = os.fstat(int(name)).st_mode
        except OSError as exc:
            if exc.errno == errno.EBADF:
                continue
            raise
        if int(name) > 2 or stat.S_ISSOCK(mode):
            raise ValueError("Unexpected inherited descriptor")
    lib = ctypes.CDLL("libseccomp.so.2")
    ptr = ctypes.c_void_p
    lib.seccomp_init.restype = ptr
    lib.seccomp_rule_add.argtypes = [ptr, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint]
    lib.seccomp_attr_set.argtypes = [ptr, ctypes.c_int, ctypes.c_uint]
    lib.seccomp_load.argtypes = [ptr]
    lib.seccomp_release.argtypes = [ptr]
    ctx = lib.seccomp_init(0x7fff0000)  # SCMP_ACT_ALLOW
    if not ctx:
        raise ValueError("No kernel filter")
    try:
        # Reject alternate ABIs and require synchronized rules on every thread.
        if lib.seccomp_attr_set(ctx, 4, 1) != 0:  # SCMP_FLTATR_CTL_TSYNC
            raise ValueError("Cannot synchronize filter")
        for call in (b"socket", b"socketpair", b"connect", b"accept", b"accept4", b"bind",
                     b"listen", b"sendto", b"sendmsg", b"sendmmsg", b"recvmsg", b"recvmmsg",
                     b"io_uring_setup", b"pidfd_getfd", b"setns", b"unshare", b"ptrace"):
            number = lib.seccomp_syscall_resolve_name(call)
            if number < 0 or lib.seccomp_rule_add(ctx, 0x00050000 | errno.EPERM, number, 0):
                raise ValueError("Cannot apply network restriction")
        if lib.seccomp_load(ctx):
            raise ValueError("Kernel rejected filter")
    finally:
        lib.seccomp_release(ctx)
    after = Path("/proc/self/status").read_text()
    if "NoNewPrivs:\t1" not in after or "Seccomp:\t2" not in after:
        raise ValueError("Unconfirmed process restrictions")
    os.umask(0o077)
