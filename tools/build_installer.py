"""Reproduce the offline installer from checked-in skill sources with Python 3.9+."""
import argparse
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/openwalnut-ring-setup"
OUTPUT = ROOT / "openwalnut-ring-setup-v0.2.0.py"
TEMPLATE = Path(__file__).with_name("installer.py.in")


def build():
    sources = []
    for path in sorted(SKILL.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Linked path in the skill: {path}")
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        if path.suffix not in (".md", ".json", ".py", ".yaml"):
            raise ValueError(f"Unexpected source type: {path}")
        rel = path.relative_to(SKILL).as_posix()
        value = path.read_text(encoding="utf-8")
        literal = "r'''" + value + "'''"
        if "'''" in value or not value.endswith("\n"):
            literal = repr(value)
        if ast.literal_eval(literal) != value:
            raise ValueError(f"Could not encode {rel}")
        sources.append(f"\nFILES[{rel!r}]={literal}\n")
    if not (SKILL / "SKILL.md").is_file():
        raise ValueError("Missing skill entry point")
    template = TEMPLATE.read_text(encoding="utf-8")
    marker = "# BUNDLED_SKILL_FILES"
    if template.count(marker) != 1:
        raise ValueError("Check template marker")
    return template.replace(marker, "".join(sources)).encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report drift without writing")
    args = parser.parse_args()
    content = build()
    if args.check:
        if not OUTPUT.is_file() or content != OUTPUT.read_bytes():
            raise SystemExit("Installer differs from sources. Rebuild and review the diff.")
        print("Installer matches checked-in sources.")
    else:
        OUTPUT.write_bytes(content)
        print("Built", OUTPUT.name)
