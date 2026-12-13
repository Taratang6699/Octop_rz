"""Packaged supplements are installed as workspace skills."""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path

import pytest

from octop.infra.agents.experts import supplements
from octop.infra.agents.experts.supplements import install_supplements


async def test_install_supplements_copies_each_skill_once(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    alpha = tmp_path / "alpha" / "SKILL.md"
    beta = tmp_path / "beta" / "SKILL.md"
    alpha.parent.mkdir()
    beta.parent.mkdir()
    alpha.write_text("alpha body\n", encoding="utf-8", newline="\n")
    beta.write_text("beta body\n", encoding="utf-8", newline="\n")
    monkeypatch.setattr(
        "octop.infra.agents.experts.supplements.supplement_paths",
        lambda: [alpha, beta],
    )

    class _Workspace:
        def __init__(self) -> None:
            self.files = {"skills/alpha/SKILL.md": b"kept\n"}
            self.uploads = 0

        async def aexists(self, path: str) -> bool:
            return path in self.files

        async def aupload_many(self, pairs: list[tuple[str, bytes]]) -> None:
            self.uploads += 1
            for path, data in pairs:
                self.files[path] = data

    workspace = _Workspace()
    await install_supplements(workspace)
    assert workspace.files["skills/alpha/SKILL.md"] == b"kept\n"
    assert workspace.files["skills/beta/SKILL.md"] == b"beta body\n"
    await install_supplements(workspace)
    assert workspace.uploads == 1


@pytest.mark.parametrize("customized", [False, True])
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
async def test_legacy_assistant_brand_upgrade_preserves_user_edits(
    monkeypatch: pytest.MonkeyPatch, customized: bool, newline: str
) -> None:
    skill = supplements.supplements_dir() / "octop-assistant" / "SKILL.md"
    packaged = skill.read_text(encoding="utf-8")
    legacy = packaged.replace("融智", "Octop")
    legacy = legacy.replace("询问「Octop 怎么用」", "询问「octop 怎么用」").replace(
        "「怎么配置 Octop」", "「怎么配置 octop」"
    )
    assert sha256(legacy.encode()).hexdigest() == supplements._LEGACY_ASSISTANT_SHA256
    if customized:
        legacy += "\n我的自定义规则\n"
    original = legacy.replace("\n", newline).encode()
    dest = "skills/octop-assistant/SKILL.md"
    monkeypatch.setattr(supplements, "supplement_paths", lambda: [skill])

    class Workspace:
        def __init__(self) -> None:
            self.content = original
            self.uploads = 0

        async def aexists(self, path: str) -> bool:
            return True

        async def adownload_bytes(self, path: str) -> bytes:
            return self.content

        async def aupload_many(self, pairs: list[tuple[str, bytes]]) -> None:
            self.uploads += 1
            self.content = dict(pairs)[dest]

    workspace = Workspace()
    await install_supplements(workspace)
    assert workspace.content == (original if customized else packaged.encode())
    await install_supplements(workspace)
    assert workspace.uploads == (0 if customized else 1)


def test_packaged_assistant_uses_rongzhi_identity() -> None:
    text = (supplements.supplements_dir() / "octop-assistant" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    assert "你是 融智 助手" in text
    assert "你是 Octop 助手" not in text
    assert "`octop`" in text
    assert "https://github.com/TencentCloud/Octop" in text
