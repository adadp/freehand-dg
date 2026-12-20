"""Regression coverage for the Windows workbench's Open working folder action."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from freehand import workbench


class TestOpenWorkingFolder(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name).resolve() / "Test folder שלום"
        self.folder.mkdir()
        controller = SimpleNamespace(agent=SimpleNamespace(cfg={}), cwd=self.folder)
        self.panel = workbench.Workbench.__new__(workbench.Workbench)
        self.panel.hub = SimpleNamespace(controller=lambda sid: controller)

    def request(self):
        return self.panel._post("open-folder", {"session": "demo", "path": "ignored"})

    def test_uses_the_session_directory_and_never_the_hidden_runner(self):
        with patch.object(workbench.oscompat, "WINDOWS", True), patch.object(workbench, "run") as run, \
                patch.object(workbench.os, "startfile", create=True) as launch:
            self.assertEqual(self.request(), {"ok": True})
            launch.assert_called_once_with(str(self.folder), "explore")
            run.assert_not_called()

    def test_failure_is_reported_and_missing_directory_is_not_launched(self):
        with patch.object(workbench.oscompat, "WINDOWS", True), \
                patch.object(workbench.os, "startfile", side_effect=OSError("failed"), create=True) as launch:
            with self.assertRaises(workbench.WorkbenchError) as failure:
                self.request()
            self.assertEqual(failure.exception.status, 409)
            self.folder.rmdir()
            with self.assertRaises(workbench.WorkbenchError) as missing:
                self.request()
            self.assertEqual(missing.exception.status, 409)
            self.assertEqual(launch.call_count, 1)

    def test_non_windows_dispatch_is_preserved(self):
        with patch.object(workbench.oscompat, "WINDOWS", False), patch.object(workbench, "run") as run, \
                patch.object(workbench.oscompat, "open_folder_argv", return_value=["test-open"]) as argv:
            self.assertEqual(self.request(), {"ok": True})
            argv.assert_called_once_with(str(self.folder))
            run.assert_called_once_with(self.folder, ["test-open"])
