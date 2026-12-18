"""Fail when README.md's Skills table and the skills/ folder disagree."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    skills = {path.name for path in (ROOT / "skills").iterdir() if (path / "SKILL.md").is_file()}
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    section = readme.partition("## Skills")[2].partition("\n## ")[0]
    listed = set(re.findall(r"^\| `([^`]+)` \|", section, re.MULTILINE))
    missing, extra = sorted(skills - listed), sorted(listed - skills)
    if missing or extra:
        sys.exit(f"README.md Skills table: missing {missing or 'none'}, not a skill {extra or 'none'}")
    print(f"README.md lists all {len(skills)} skills")


if __name__ == "__main__":
    main()
