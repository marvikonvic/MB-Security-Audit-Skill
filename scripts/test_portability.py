"""Rehearse local filesystem failures without changing global permissions."""
import ctypes
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import install_portable
from private_io import checked_path, private_dir, publish, read_bytes, staging, write_new
from skill_inventory import MANIFEST, digest


class Portability(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.out = self.root / "Pregled Čačak 東京"
        self.pin = digest((install_portable.ROOT / MANIFEST).read_bytes())

    def test_unicode_file(self):
        data = "Izveštaj · Преглед · 東京".encode()
        path = self.out / "žć.json"
        write_new(path, data)
        self.assertEqual(read_bytes(path, root=self.out), data)

    def test_long_nested_path(self):
        path = self.root / ("a" * 50) / ("b" * 50) / ("c" * 40) / "δ.txt"
        write_new(path, b"complete")
        self.assertEqual(read_bytes(path), b"complete")

    def test_oversized_component(self):
        with self.assertRaises((ValueError, OSError)):
            write_new(self.root / ("x" * 300), b"invalid")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_permissions(self):
        private_dir(self.out)
        path = self.out / "private"
        write_new(path, b"data")
        if os.name != "nt":
            self.assertEqual(self.out.stat().st_mode & 0o777, 0o700)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            return
        # Read the protected DACL flag on the parent, independent of account names.
        security = ctypes.WinDLL("advapi32", use_last_error=True)
        data = ctypes.create_string_buffer(65536)
        size = ctypes.c_uint32()
        self.assertTrue(security.GetFileSecurityW(str(self.out), 4, data, len(data), ctypes.byref(size)))
        flags = ctypes.c_ushort()
        revision = ctypes.c_uint32()
        self.assertTrue(security.GetSecurityDescriptorControl(data, ctypes.byref(flags), ctypes.byref(revision)))
        self.assertEqual(flags.value & 0x1004, 0x1004)

    def test_permission_denied(self):
        with patch("private_io.private_dir", side_effect=PermissionError):
            self.assertRaises(PermissionError, write_new, self.out, b"data")
        self.assertFalse(list(self.root.iterdir()))

    def test_interrupted_flush(self):
        with patch("private_io.os.fsync", side_effect=OSError):
            self.assertRaises(OSError, write_new, self.out, b"partial")
        self.assertFalse(list(self.root.iterdir()))

    def test_interrupted_directory(self):
        with self.assertRaises(KeyboardInterrupt), staging(self.out) as pending:
            private_dir(pending)
            write_new(pending / "one", b"incomplete")
            raise KeyboardInterrupt
        self.assertFalse(list(self.root.iterdir()))

    def test_concurrent_file(self):
        with self.assertRaises(FileExistsError), staging(self.out) as pending:
            pending.write_bytes(b"late")
            self.out.write_bytes(b"first")
        self.assertEqual(self.out.read_bytes(), b"first")
        self.assertEqual(list(self.root.iterdir()), [self.out])

    def test_existing_empty_directory(self):
        source = private_dir(self.root / "candidate")
        private_dir(self.out)
        self.assertRaises(FileExistsError, publish, source, self.out)
        self.assertTrue(source.exists())

    def test_linked_parent(self):
        actual = private_dir(self.root / "actual")
        try:
            self.out.symlink_to(actual, target_is_directory=True)
        except OSError as exc:
            if getattr(exc, "winerror", None) != 1314:
                raise
            # Simulate the Windows reparse attribute if the account lacks symlink rights.
            self.out.mkdir()
            original = Path.lstat

            def flagged(path):
                if path == self.out:
                    from types import SimpleNamespace
                    return SimpleNamespace(st_mode=original(path).st_mode, st_file_attributes=0x400)
                return original(path)

            with patch.object(Path, "lstat", flagged):
                self.check_link()
        else:
            self.check_link()
        self.assertFalse(list(actual.iterdir()))

    def check_link(self):
        self.assertRaises(ValueError, checked_path, self.out / ".." / "child")
        self.assertRaises(ValueError, install_portable.install, self.out / "skill", self.pin)
        self.assertRaises(ValueError, write_new, self.out / "data", b"private")

    def test_hard_link_destination(self):
        original = self.root / "original"
        original.write_bytes(b"first")
        self.out.hardlink_to(original)
        self.assertRaises(FileExistsError, write_new, self.out, b"late")
        self.assertEqual(original.read_bytes(), b"first")

    def test_escape_root(self):
        private_dir(self.out)
        self.assertRaises(ValueError, checked_path, self.out / ".." / "outside", self.out)

    def test_interrupted_installation(self):
        with patch("install_portable.publish", side_effect=InterruptedError), \
                patch("install_portable.subprocess.run"):
            self.assertRaises(InterruptedError, install_portable.install, self.out, self.pin)
        self.assertFalse(list(self.root.iterdir()))

    def test_install_collision(self):
        def concurrent_install(*args, **kwargs):
            self.out.mkdir()
            (self.out / "sentinel").write_bytes(b"original")

        with patch("install_portable.subprocess.run", side_effect=concurrent_install):
            self.assertRaises(FileExistsError, install_portable.install, self.out, self.pin)
        self.assertEqual((self.out / "sentinel").read_bytes(), b"original")
        self.assertEqual(list(self.root.iterdir()), [self.out])

    def test_strict_requires_isolated_process(self):
        import installation
        with patch.object(installation.sys, "flags") as flags:
            flags.isolated = 0
            self.assertRaises(ValueError, installation.isolate)

    def test_strict_no_portable_fallback(self):
        import installation
        for platform in ("win32", "darwin"):
            with patch.object(installation.sys, "platform", platform):
                self.assertRaisesRegex(ValueError, "Linux", installation.isolate)
