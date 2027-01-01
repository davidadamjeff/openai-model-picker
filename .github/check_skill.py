# /// script
# dependencies = ["pyyaml"]
# ///
"""Checks that the skill can be loaded and that its links work. Run: uv run .github/check_skill.py"""
import re
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
skill = next(path for path in (ROOT / "SKILL.md", *ROOT.glob("*/SKILL.md")) if path.exists())
front = yaml.safe_load(re.match(r"---\n(.*?)\n---\n", skill.read_text(encoding="utf-8"), re.S)[1])
assert re.fullmatch(r"[a-z0-9-]{1,64}", front["name"]), "the name needs small letters, numbers and hyphens"
assert 0 < len(front["description"]) <= 1024, "the description is empty or too long"

agent = skill.parent / "agents/openai.yaml"
if agent.exists():
    assert yaml.safe_load(agent.read_text(encoding="utf-8"))["interface"]["display_name"], "no display_name"

for page in ROOT.rglob("*.md"):
    for link in re.findall(r"\]\(([^)#\s]+)", page.read_text(encoding="utf-8")):
        assert "://" in link or link.startswith("mailto:") or (page.parent / link).exists(), f"{page.name}: {link}"

changelog = ROOT / "CHANGELOG.md"
tags = subprocess.run(["git", "tag", "--sort=-v:refname"], cwd=ROOT, capture_output=True, text=True).stdout.split()
if changelog.exists() and tags:
    newest = re.search(r"^## v?(\S+)", changelog.read_text(encoding="utf-8"), re.M)[1]
    assert newest == tags[0].removeprefix("v"), f"the changelog has {newest}, but the newest tag is {tags[0]}"
print("The skill looks right.")
