"""The solution builds and its tests pass (copied to a temp folder so bin/obj stay out of the repo)."""
import re
import shutil
import subprocess

import pytest

from conftest import SRC

SOLUTION = "ContosoDispatch.slnx"      # the only solution in src/, found by dotnet test
EXPECTED = 11


@pytest.mark.skipif(not shutil.which("dotnet"), reason="needs the .NET 10 SDK")
def test_dotnet_test_passes(tmp_path):
    work = tmp_path / "src"
    shutil.copytree(SRC, work, ignore=shutil.ignore_patterns("bin", "obj", "out", "lab", "*.log", "*.pid", "token"))
    r = subprocess.run(["dotnet", "test"], cwd=work, capture_output=True, text=True, timeout=1500)
    out = r.stdout + r.stderr
    assert r.returncode == 0, out[-4000:]
    passed = sum(int(n) for n in re.findall(r"Passed:\s+(\d+)", out)) or sum(
        int(n) for n in re.findall(r"succeeded: (\d+)", out))
    failed = sum(int(n) for n in re.findall(r"Failed:\s+(\d+)", out))
    assert failed == 0 and passed == EXPECTED, out[-3000:]
