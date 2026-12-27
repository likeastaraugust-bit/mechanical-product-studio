"""Preview or apply one-way sync of registered shared Skill files."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

SITE = Path(__file__).resolve().parent
SKILLS = SITE.parent / ".agents/skills"
REGISTRY = SITE / "shared.json"


def sync(root=SKILLS, registry=REGISTRY, *, apply=False, check=False):
    root = root.resolve()
    data = json.loads(registry.read_text(encoding="utf-8"))
    changed_source = False
    changes = []
    for rel, record in data.items():

        def path(name):
            p = root / name / rel
            if (
                not p.is_file()
                or p.resolve() != p.absolute()
                or not p.resolve().is_relative_to(root.resolve() / name)
                or name in {"", ".", ".."}
                or Path(name).name != name
            ):
                raise ValueError(f"Bad shared file {p}")
            return p

        original = path(record["source"]).read_bytes()
        new = sha256(original).hexdigest()
        old = record["sha256"]
        for target in record["targets"]:
            p = path(target)
            current = sha256(p.read_bytes()).hexdigest()
            if current == new:
                continue
            if current != old:
                raise ValueError(f"Independent edit, merge manually: {p}")
            changes.append((p, original))
        if new != old:
            print(f"{record['source']}/{rel}: {old[:10]} -> {new[:10]}")
            changed_source = True
            record["sha256"] = new
    for p, _ in changes:
        print(f"  update {p}")
    dirty = bool(changes) or changed_source
    if check and dirty:
        raise ValueError("Shared skill files changed, run site/sync_skills.py")
    if dirty and apply:
        for p, body in changes:
            p.write_bytes(body)
        registry.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return dirty


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    modes = ap.add_mutually_exclusive_group()
    modes.add_argument("--apply", action="store_true")
    modes.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if not sync(apply=args.apply, check=args.check):
        print("Shared files match the registry")
