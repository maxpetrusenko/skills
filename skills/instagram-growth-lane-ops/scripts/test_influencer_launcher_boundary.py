"""Offline launcher-contract probe. Never imports or runs the real lane modules."""
import ast
import pathlib
import subprocess
import sys
import types
import unittest
from unittest.mock import Mock, patch

SOURCE = pathlib.Path.home() / '.hermes/scripts/ig_influencer_replies_daily.py'
TREE = ast.parse(SOURCE.read_text())
GO = next(node for node in TREE.body if isinstance(node, ast.FunctionDef) and node.name == '_go')
CODE = compile(ast.Module(body=[GO], type_ignores=[]), str(SOURCE), 'exec')

class LauncherBoundary(unittest.TestCase):
    def probe(self, arguments, main_rc):
        fake_lane = types.ModuleType('ig_engage')
        fake_lane.main = Mock(return_value=main_rc)
        fake_process = types.ModuleType('subprocess')
        fake_process.run = Mock(return_value=types.SimpleNamespace(stdout='', stderr='', returncode=0))
        fake_process.TimeoutExpired = subprocess.TimeoutExpired
        fake_process.DEVNULL = subprocess.DEVNULL
        scope = {'H': SOURCE.parent, 'sys': types.SimpleNamespace(argv=['probe'] + arguments, executable='never-executed')}
        exec(CODE, scope)
        with patch.dict(sys.modules, {'ig_engage': fake_lane, 'subprocess': fake_process}):
            result = scope['_go']()
        return result, fake_process.run.call_args_list

    def test_normal_watcher_return_runs_both_followups(self):
        result, calls = self.probe([], 0)
        self.assertEqual(result, 0)
        self.assertEqual(len(calls), 2)
        self.assertEqual(pathlib.Path(calls[0].args[0][1]).name, 'comp_stripe.py')
        self.assertEqual(pathlib.Path(calls[1].args[0][1]).name, 'followup_send.py')

    def test_failed_watcher_still_runs_both_followups(self):
        result, calls = self.probe([], 1)
        self.assertEqual(result, 1)
        self.assertEqual(len(calls), 2)

    def test_full_dry_run_flag_does_not_suppress_followups(self):
        result, calls = self.probe(['--dry-run'], 0)
        self.assertEqual(result, 0)
        self.assertEqual(len(calls), 2)

    def test_literal_dry_flag_suppresses_followups(self):
        result, calls = self.probe(['--dry'], 0)
        self.assertEqual(result, 0)
        self.assertEqual(calls, [])

if __name__ == '__main__':
    unittest.main(verbosity=2)
