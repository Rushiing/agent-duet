import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/agent-duet/scripts/duet.py"
FAKE = r"""#!/usr/bin/env python3
import json,os,sys
args=sys.argv[1:]
assert os.environ["AGENT_DUET_CHILD"]=="1"
assert "secret-test" not in str(args)
data=sys.stdin.read()
assert "secret-test" in data
sid="thread_12345"
if os.getenv("RESUME"):
    assert sid in args
if os.getenv("CHANGE"):
    sid="thread_other"
def emit(**obj):
    print(json.dumps(obj))
if "exec" in args:
    assert "read-only" in args and "never" in args
    emit(type="thread.started",thread_id=sid)
    emit(type="item.completed",item={"type":"agent_message","text":"answer"})
    if not os.getenv("PARTIAL"):
        emit(type="turn.completed")
else:
    assert "--sandbox" in args and "--dangerously-skip-permissions" not in args
    assert json.loads(data)["message"]["content"].endswith("secret-test")
    model=args[args.index("--model")+1] if "--model" in args else "default"
    emit(event="init",init={"model":model})
    emit(event="result",result={"conversation_id":sid,"status":"SUCCESS","response":"answer"})
"""


class TestDuet(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.project = self.home / "test project"
        self.project.mkdir()
        self.fake = self.home / "fake"
        self.fake.write_text(FAKE)
        self.fake.chmod(0o700)

    def call(self, *args, ok=True, **env):
        settings = dict(
            PATH=os.environ["PATH"],
            HOME=str(self.home),
            AGENT_DUET_CODEX=str(self.fake),
            AGENT_DUET_AGY=str(self.fake),
        )
        settings.update(env)
        result = subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            env=settings,
            cwd=self.project,
            input="secret-test",
            text=True,
            capture_output=True,
        )
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(result.stdout)
        self.assertNotIn("secret-test", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_roundtrip(self):
        for peer in ("codex", "agy", "neon"):
            key = self.call(peer, "split")["continuation"]
            args = [peer, "handoff", "--continue-with", key]
            result = self.call(*args, RESUME="1")
            self.assertEqual(result, dict(peer=peer, continuation=key, answer="answer"))
            self.call(*args, CHANGE="1", ok=False)
        self.assertFalse(list(self.project.iterdir()))
        for file in (self.home / ".local/state").rglob("*"):
            if file.is_file():
                self.assertEqual(file.read_text(), "thread_12345")

    def test_isolation(self):
        key = self.call("agy", "review")["continuation"]
        self.call("codex", "review", "--continue-with", key, ok=False)
        self.project = self.home / "other"
        self.project.mkdir()
        self.call("agy", "review", "--continue-with", key, ok=False)
        self.call("agy", "review", "--continue-with", "../escape", ok=False)

    def test_errors(self):
        self.call("codex", "discuss", PARTIAL="1", ok=False)
        self.call("agy", "review", AGENT_DUET_CHILD="1", ok=False)
        self.call("agy", "review", AGENT_DUET_AGY="/missing/agy", ok=False)

    def test_doctor_and_local_executable(self):
        self.assertEqual(self.call("doctor")["agy"], str(self.fake))
        local = self.project / "agy"
        local.write_text(FAKE)
        local.chmod(0o700)
        self.assertIsNone(self.call("doctor", AGENT_DUET_AGY=str(local))["agy"])
