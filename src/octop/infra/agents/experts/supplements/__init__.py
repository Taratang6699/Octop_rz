"""Install packaged supplements as workspace skills."""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from typing import Any

# Only upgrade the unmodified packaged assistant; preserve user edits.
_LEGACY_ASSISTANT_SHA256 = "da4c0c743f0e9177625a68d167d7fae3eb5472205d92181a83e7a01c081b311f"


def supplements_dir() -> Path:
    """Directory of packaged skill supplements (``<slug>/SKILL.md``)."""
    return Path(__file__).resolve().parent


def supplement_paths() -> list[Path]:
    """Packaged ``SKILL.md`` files, in skill-slug order."""
    skills: list[Path] = []
    for path in sorted(supplements_dir().iterdir()):
        if path.name.startswith((".", "__")) or not path.is_dir():
            continue
        skill = path / "SKILL.md"
        if skill.is_file():
            skills.append(skill)
    return skills


def _skill_files(skill_md: Path) -> list[tuple[str, bytes]]:
    root = skill_md.parent
    slug = root.name
    pairs: list[tuple[str, bytes]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if any(part.startswith((".", "__")) for part in rel.parts):
            continue
        pairs.append((f"skills/{slug}/{rel.as_posix()}", path.read_bytes()))
    return pairs


async def install_supplements(workspace: Any) -> None:
    """Copy each packaged skill into ``skills/<slug>/`` once.

    BackendWorkspace remaps that path under ``.octop/skills/`` for new agents.
    Existing skills are preserved, except the known unmodified legacy assistant.
    Its product copy is upgraded without overwriting user-customized skills.
    """
    pairs: list[tuple[str, bytes]] = []
    for skill in supplement_paths():
        dest = f"skills/{skill.parent.name}/SKILL.md"
        if await workspace.aexists(dest):
            if skill.parent.name != "octop-assistant":
                continue
            current = await workspace.adownload_bytes(dest)
            normalized = current.replace(b"\r\n", b"\n")
            if sha256(normalized).hexdigest() != _LEGACY_ASSISTANT_SHA256:
                continue
        pairs.extend(_skill_files(skill))
    if pairs:
        await workspace.aupload_many(pairs)
