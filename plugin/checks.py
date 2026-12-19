from engine import compare_api, migrate
import tempfile, sys, subprocess
from pathlib import Path

SAMPLE = {"old": "def call(delay): pass", "new": "def call(timeout): pass"}


def benchmark():
    src = "import api as a\nassert a.call(delay=7)==7  # delay= stays here\n"
    diff = compare_api(**SAMPLE)
    r = migrate(src, "api.call", "delay", "timeout")
    assert r["edits"] == 1 and "# delay=" in r["source"]
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "api.py").write_text("def call(timeout): return timeout\n")
        codes = [
            subprocess.run(
                [sys.executable, "-c", x], cwd=t, capture_output=True
            ).returncode
            for x in (src, r["source"])
        ]
        assert codes == [1, 0]
    return dict(signatures=diff, exit_codes=codes, patch=r["diff"])


def test_shadow():
    assert (
        migrate(
            "import api\ndef f(api): api.call(delay=1)", "api.call", "delay", "timeout"
        )["edits"]
        == 0
    )


def test_conflict():
    assert migrate(
        "import api\napi.call(delay=1,**extra)", "api.call", "delay", "timeout"
    )["blocked"] == [2]
