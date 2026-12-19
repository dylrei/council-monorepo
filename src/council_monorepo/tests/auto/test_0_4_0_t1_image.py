"""AUTO 0.4.0 T1: submodules and `vim` in the devcontainer (R1, R2).

Both are also verified by live check LC1 (`050_requirements/0_4_0-AUTO.md`).
"""

from __future__ import annotations

import re

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.auto.texts import unbuilt

DEVCONTAINER = ROOT / ".devcontainer"


@unbuilt("T1")
def test_r1_the_entrypoint_initializes_submodules_without_stopping_on_failure():
    text = (DEVCONTAINER / "entrypoint.sh").read_text().replace("\\\n", " ")
    lines = [
        line
        for line in text.splitlines()
        if "submodule" in line and "update" in line and not line.strip().startswith("#")
    ]
    assert len(lines) == 1, lines
    line = lines[0]
    assert "--init" in line and "--remote" not in line
    assert "runuser -u council" in line
    assert line.strip().startswith(("if ", "if !")) or "||" in line
    # After the block that clones or reuses the clone, and before the main process.
    position = text.index(line)
    assert text.index("git clone") < text.index("\nfi\n", text.index("git clone"))
    assert text.index("\nfi\n", text.index("git clone")) < position
    assert position < text.rindex("exec setpriv")


@unbuilt("T1")
def test_r2_the_image_includes_vim():
    text = (DEVCONTAINER / "Dockerfile").read_text().replace("\\\n", " ")
    installs = re.findall(r"apt-get install[^&\n]*", text)
    assert any("vim" in install.split() for install in installs), installs
