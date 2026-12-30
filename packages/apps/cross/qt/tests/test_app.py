"""Application smoke test."""

import os
import subprocess
import sys


def test_offscreen_smoke():
    env = dict(os.environ)
    env["QT_QPA_PLATFORM"] = "offscreen"
    result = subprocess.run(
        [sys.executable, "-m", "kernel_companion", "--smoke"],
        env=env,
        timeout=15,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr + result.stdout
