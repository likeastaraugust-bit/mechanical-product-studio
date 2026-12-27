"""Bundle only an independently reviewed pilot and its matching sources."""

from pathlib import Path
import argparse
import hashlib
import json
import os
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SKILL = ROOT / ".agents/skills/humanoid-robot-studio"
UNIT = "P001/R42"


def pack(batch, output):
    sys.path.insert(0, str(SKILL / "scripts"))
    import flow

    os.chdir(batch)
    flow.passed(UNIT)
    src = Path("source") / UNIT
    for name, h in flow.read(src / "parameters.json")["skill"].items():
        flow.need(
            flow.digest((SKILL / name).read_bytes()) == h, "Skill changed: " + name
        )
    seal = flow.read(Path("qa") / UNIT / "snapshot.json")
    flow.need(
        flow.read("scope.json")["sample"] == UNIT, "Only the R42 pilot is supported"
    )
    ledger = {}
    with zipfile.ZipFile(output, "x", zipfile.ZIP_DEFLATED) as z:

        def add(name, data, origin, license):
            flow.need(name not in ledger, name)
            ledger[name] = {
                "sha256": hashlib.sha256(data).hexdigest(),
                "bytes": len(data),
                "source": origin,
                "terms": license,
            }
            z.writestr("RP1-R42/" + name, data)

        def include(p, name, origin, license):
            flow.need(not p.is_symlink(), str(p))
            if p.name.startswith(".") or p.name == "__pycache__" or p.suffix == ".pyc":
                return
            if p.is_file():
                add(name, p.read_bytes(), origin, license)
            else:
                for q in sorted(p.iterdir()):
                    include(q, name + "/" + q.name, origin, license)

        notice = "examples/rp1/NOTICE.md"
        for name in [
            "source/" + UNIT,
            "out/" + UNIT,
            "qa/" + UNIT + "/snapshot.json",
            "qa/" + UNIT + "/review.json",
            "scope.json",
            "catalog.json",
            "selection.json",
            "choose.html",
            "products.csv",
        ]:
            include(Path(name), "batch/" + name, "R42 " + seal["digest"], notice)
        for name in ("tools", "source", "rebuild.py"):
            recipe = src / "original" if name == "source" else src / "recipe" / name
            for f in recipe.rglob("*") if recipe.is_dir() else [recipe]:
                if f.is_file():
                    dest = (
                        HERE / name / f.relative_to(recipe)
                        if recipe.is_dir()
                        else HERE / name
                    )
                    flow.need(
                        f.read_bytes() == dest.read_bytes(), "Recipe changed: " + name
                    )
            include(recipe, "examples/rp1/" + name, "batch/" + str(recipe), notice)
        for name in ("README.md", "NOTICE.md", "verify.py"):
            include(
                HERE / name, "examples/rp1/" + name, "Mechanical Product Studio", notice
            )
        include(
            SKILL,
            "skills/" + SKILL.name,
            "Mechanical Product Studio",
            "LICENSE + embedded notices",
        )
        include(ROOT / "LICENSE", "LICENSE", "Mechanical Product Studio", "MIT")
        add(
            "index.html",
            b'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=batch/out/P001/R42/index.html"><a href="batch/out/P001/R42/index.html">R42</a>',
            "launcher",
            "MIT",
        )
        add(
            "README.md",
            (HERE / "README.md")
            .read_bytes()
            .replace(b"](NOTICE.md)", b"](examples/rp1/NOTICE.md)"),
            "examples/rp1/README.md",
            "MIT",
        )
        links = {
            "index.html": ["batch/out/" + UNIT + "/index.html"],
            "examples/rp1/rebuild.py": [
                "examples/rp1/tools/",
                "examples/rp1/source/",
                "skills/" + SKILL.name + "/",
            ],
            "examples/rp1/verify.py": [
                "skills/" + SKILL.name + "/scripts/requirements.txt",
                "batch/",
            ],
            "batch/out/" + UNIT + "/": [
                "batch/source/" + UNIT + "/",
                "batch/scope.json",
            ],
            "batch/qa/" + UNIT + "/": [
                "batch/out/" + UNIT + "/",
                "batch/source/" + UNIT + "/",
                "batch/scope.json",
            ],
            "batch/source/" + UNIT + "/": [
                "skills/" + SKILL.name + "/",
                "batch/scope.json",
            ],
        }
        for path, record in ledger.items():
            record["dependencies"] = next(
                (deps for prefix, deps in links.items() if path.startswith(prefix)), []
            )
        z.writestr(
            "RP1-R42/manifest.json", json.dumps(ledger, indent=2, ensure_ascii=False)
        )
    with zipfile.ZipFile(output) as z:
        flow.need(z.testzip() is None, "archive checksum")
    output.with_suffix(".zip.sha256").write_text(
        flow.digest(output.read_bytes()) + "  " + output.name + "\n"
    )
    print(output, len(ledger))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("batch", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    pack(args.batch.resolve(), args.output.resolve())
