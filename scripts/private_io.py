"""Bounded local reads and exclusive publication under an operator-owned parent."""
from contextlib import contextmanager
import ctypes
import os
from pathlib import Path
import stat
import sys
import tempfile


def checked_path(value, root=None):
    raw = os.fspath(value)
    if raw.startswith(("//", "\\\\")) or "://" in raw:
        raise ValueError("Local path required")
    path = Path(value)
    if os.name == "nt" and (":" in raw[len(path.drive):] or
                            any(p.endswith((" ", ".")) and p not in (".", "..")
                                for p in path.parts)):
        raise ValueError("Invalid local path")
    # Walk before normalizing '..' to avoid crossing a link followed by a parent.
    current = Path(path.anchor) if path.is_absolute() else Path.cwd()
    for part in path.parts[int(path.is_absolute()):]:
        if part == "..":
            current = current.parent
            continue
        current /= part
        try:
            info = current.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            if sys.platform == "darwin" and str(current) in ("/tmp", "/var", "/etc"):
                current = current.resolve(strict=True)
                continue
            raise ValueError("Linked path refused")
    if root is not None and not current.is_relative_to(checked_path(root)):
        raise ValueError("Outside approved root")
    return current


def read_bytes(path, limit=4 * 1024 * 1024, root=None):
    target = checked_path(path, root)
    before = target.lstat()
    if not stat.S_ISREG(before.st_mode) or before.st_size > limit:
        raise ValueError("Expected bounded regular file")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
    with os.fdopen(os.open(target, flags), "rb") as stream:
        if not os.path.samestat(before, os.fstat(stream.fileno())):
            raise ValueError("Input changed")
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Input exceeds limit")
    return data


def _windows_directory(path):
    # Create with a protected DACL from the first instant. Only owner and SYSTEM.
    from ctypes import wintypes

    class Attributes(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("descriptor", ctypes.c_void_p),
                    ("inherit", wintypes.BOOL)]

    security = ctypes.WinDLL("advapi32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    descriptor = ctypes.c_void_p()
    acl = "D:P(A;OICI;FA;;;OW)(A;OICI;FA;;;SY)"
    if not security.ConvertStringSecurityDescriptorToSecurityDescriptorW(
            acl, 1, ctypes.byref(descriptor), None):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        attrs = Attributes(ctypes.sizeof(Attributes), descriptor, False)
        if not kernel.CreateDirectoryW(str(path), ctypes.byref(attrs)):
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        kernel.LocalFree(descriptor)


def private_dir(path):
    path = checked_path(path)
    if not path.parent.is_dir():
        private_dir(path.parent)
    if os.name == "nt":
        _windows_directory(path)
    else:
        path.mkdir(mode=0o700)
        info = path.stat()
        if info.st_uid != os.geteuid() or info.st_mode & 0o077:
            raise PermissionError("Private directory required")
    return path


def publish(source, target):
    """Atomic no-replace rename. Refuse unsupported filesystems."""
    source, target = checked_path(source), checked_path(target)
    if target.exists():
        raise FileExistsError(target)
    if os.name == "nt":
        source.rename(target)
        return
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        status = libc.renameat2(-100, os.fsencode(source), -100, os.fsencode(target), 1)
    elif sys.platform == "darwin" and hasattr(libc, "renamex_np"):
        status = libc.renamex_np(os.fsencode(source), os.fsencode(target), 4)
    else:
        raise OSError("Exclusive rename unavailable")
    if status:
        number = ctypes.get_errno()
        raise OSError(number, os.strerror(number))


@contextmanager
def staging(destination):
    target = checked_path(destination)
    if target.exists():
        raise FileExistsError(target)
    if not target.parent.exists():
        private_dir(target.parent)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        folder = private_dir(Path(temp) / "private")
        candidate = folder / "result"
        yield candidate
        checked_path(candidate, folder)
        if candidate.is_dir() and os.name != "nt":
            candidate.chmod(0o700)
        publish(candidate, target)


def write_new(path, data):
    with staging(path) as pending:
        with os.fdopen(os.open(pending, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                              getattr(os, "O_BINARY", 0), 0o600), "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
