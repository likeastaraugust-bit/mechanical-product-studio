"""Run from a dedicated, revision-specific batch directory. Python 3.10+."""

import argparse
import csv
import hashlib
import io
import json
import math
import re
import zipfile
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FORMATS = [
    "interactive",
    "autoplay",
    "mp4",
    "step",
    "stl",
    "urdf",
    "fcstd",
    "dxf",
    "dwg",
    "pdf",
    "lesson",
    "bom",
    "report",
]
PLAN = Path("scope.json")
GATE = Path("approval.json")


def need(test, msg):
    if not test:
        raise ValueError(msg)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def write(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(
        json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def key(s):
    need(
        isinstance(s, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,62}", s),
        f"invalid ID {s}",
    )
    return s


def names(items):
    ids = [key(p["id"]) for p in items]
    need(ids and len({i.lower() for i in ids}) == len(ids), "missing or duplicate ID")
    return ids


def rows(path):
    ext = path.suffix.lower()
    if ext == ".xlsx":
        import openpyxl

        book = openpyxl.load_workbook(path, read_only=True, data_only=True)
        for sheet in book:
            it = sheet.values
            header = next(it, [])
            for n, row in enumerate(it, 2):
                yield f"{sheet.title}/{n}", dict(zip(header, row))
    else:
        try:
            text = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            text = path.read_text(encoding="gb18030")
        if ext in (".csv", ".tsv"):
            yield from enumerate(
                csv.DictReader(
                    io.StringIO(text), delimiter="\t" if ext == ".tsv" else ","
                ),
                2,
            )
        else:
            need(
                ext in (".txt", ".md"),
                "Extract PDF, web or non-tabular sources into traceable CSV first",
            )
            yield from enumerate(({"name": s} for s in text.splitlines()), 1)


def intake(src):
    need(
        not Path("catalog.json").exists() and not PLAN.exists(),
        "Use a new revision directory",
    )
    products = []
    for origin, row in rows(src):
        r = {
            str(k).strip().lower(): str(v).strip()
            for k, v in row.items()
            if v is not None and str(v).strip()
        }
        if not r:
            continue

        def field(keys, r=r):
            return next((r[k] for k in keys.split() if k in r), "")

        model = field("model 型号 规格型号 sku 产品型号")
        name = field("name product 名称 产品名 产品名称 品名 商品名称") or model
        need(name, f"check header / row {origin}")
        products.append(
            {
                "id": f"P{len(products) + 1:03}",
                "name": name,
                "model": model,
                "origin": str(origin),
                "raw": r,
                "scores": [0, 0, 0],
                "reason": "",
                "sources": [],
                "gaps": "待查",
                "effort": "待估",
                "units": [],
            }
        )
    need(products, "empty catalog")
    write(
        "catalog.json",
        {
            "source": src.name,
            "sha256": digest(src.read_bytes()),
            "products": products,
            "formats": ["interactive", "step", "pdf", "bom"],
        },
    )
    print(len(products), "catalog rows. Enrich catalog.json before menu.")


def menu():
    d = read("catalog.json")
    names(d["products"])
    for p in d["products"]:
        need(
            len(p["scores"]) == 3
            and all(type(x) is int and 0 <= x <= 5 for x in p["scores"]),
            "score range",
        )
        p["rank"] = sum(x * w for x, w in zip(p["scores"], [10, 5, 5]))
        need(p["reason"] and p["effort"] != "待估", "explain ranking and effort")
        if p["units"]:
            names(p["units"])
            for u in p["units"]:
                need(
                    u["parts"] and u["name"] and p["sources"],
                    "missing evidence or parts",
                )
    d["products"].sort(key=lambda p: -p["rank"])
    # The source rows can include private fields unrelated to product selection.
    fields = "id name model rank scores reason sources gaps effort".split()
    unit_fields = "id name parts recommend pilot".split()
    view = {
        "formats": d["formats"],
        "revision": digest(Path("catalog.json").read_bytes()),
        "products": [
            {
                **{k: item[k] for k in fields},
                "units": [{k: u[k] for k in unit_fields if k in u} for u in item["units"]],
            }
            for item in d["products"]
        ],
    }
    data = json.dumps(view, ensure_ascii=False).replace("<", r"\u003c")
    Path("choose.html").write_text(
        (ASSETS / "choose.html").read_text().replace("/*CATALOG*/", data),
        encoding="utf8",
    )


def select(src):
    need(not PLAN.exists(), "scope locked; use new revision")
    c = read("catalog.json")
    s = read(src)
    need(
        s.get("revision", digest(Path("catalog.json").read_bytes()))
        == digest(Path("catalog.json").read_bytes()),
        "stale menu",
    )
    ids = names(s["products"])
    need(s["formats"] and set(s["formats"]) <= set(FORMATS), "formats")
    for p in s["products"]:
        a = next((x for x in c["products"] if p["id"] == x["id"]), None)
        need(
            a and set(names(p["units"])) <= set(names(a["units"])),
            "unknown product/unit",
        )
        units = [x for x in a["units"] if x["id"] in names(p["units"])]
        p.clear()
        p.update(
            {k: a[k] for k in ("id", "name", "model", "sources", "gaps")}, units=units
        )
        need(a["sources"] and all(x["parts"] for x in units), "unscoped")
    p, u = s["sample"].split("/")
    need(
        p in ids and u in names(s["products"][ids.index(p)]["units"]),
        "sample outside scope",
    )
    write(
        PLAN,
        {
            "catalog": c["sha256"],
            "products": s["products"],
            "formats": sorted(set(s["formats"])),
            "sample": s["sample"],
        },
    )


def snapshot(folder):
    need(folder.is_dir() and not folder.is_symlink(), f"missing {folder}")
    files = {}
    for f in sorted(folder.rglob("*")):
        need(not f.is_symlink(), "symlink not allowed")
        if f.is_file() and f.name != ".DS_Store":
            need(f.stat().st_size, f"empty {f}")
            files[f.relative_to(folder).as_posix()] = digest(f.read_bytes())
    need(files, "empty folder")
    return files


def job(unit):
    s = read(PLAN)
    jobs = {
        key(p["id"]) + "/" + key(u["id"]): (p, u)
        for p in s["products"]
        for u in p["units"]
    }
    need(unit in jobs, "outside selected batch")
    if unit != s["sample"]:
        need(GATE.is_file(), "first show sample and obtain user approval")
        g = read(GATE)
        need(
            g["user"].strip() and g["digest"] == passed(s["sample"]),
            "scope, sample or review changed",
        )
    return s, *jobs[unit], Path("source") / unit, Path("out") / unit, Path("qa") / unit


def proof(unit):
    s, _p, _u, src, out, qa = job(unit)
    files = snapshot(out)
    need("checks.json" in files, "checks.json missing")
    c = read(out / "checks.json")
    need(
        c["outputs"] == {k: v for k, v in files.items() if k != "checks.json"},
        "output changed since checks",
    )
    before = snapshot(src)
    need(
        c["inputs"] == before
        and c["unit"] == unit
        and c["scope"] == digest(PLAN.read_bytes()),
        "stale checks",
    )
    need(c["tests"] and isinstance(c["tests"], list), "missing tests")
    need(
        set(c["files"]) | set(c["held"]) == set(s["formats"])
        and not set(c["held"]) & set(c["files"]),
        "coverage",
    )
    need(c["files"] and all(c["held"].values()), "no usable output or unresolved hold")
    covered = set()
    for fmt, paths in c["files"].items():
        need(
            isinstance(paths, list) and paths and all(n in files for n in paths),
            fmt + " missing",
        )
        covered.update(paths)
    need(set(files) == covered | {"checks.json"}, "unmapped file in output")
    obj = {"unit": unit, "scope": c["scope"], "source": before, "files": files}
    return obj, digest(json.dumps(obj, sort_keys=True).encode()), qa


def passed(unit):
    obj, h, qa = proof(unit)
    r = read(qa / "review.json")
    need(read(qa / "snapshot.json") == dict(**obj, digest=h), "seal this version first")
    need(
        r["digest"] == h
        and r["reviewer"].strip()
        and r["reviewer"].strip().casefold() != r["maker"].strip().casefold()
        and r["maker"].strip(),
        "stale or self review",
    )
    need(
        r["verdict"] == "PASS" and r["blockers"] == [] and r["evidence"],
        "review incomplete",
    )
    need(
        set(r["scores"]) == set(obj["files"]) - {"checks.json"}
        and all(
            type(v) in (int, float) and math.isfinite(v) and 90 <= v <= 100
            for v in r["scores"].values()
        ),
        "score each artifact, 90 minimum",
    )
    return digest((h + digest((qa / "review.json").read_bytes())).encode())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action",
        choices=[
            "intake",
            "menu",
            "select",
            "check",
            "build",
            "seal",
            "status",
            "approve",
            "pack",
        ],
    )
    parser.add_argument("arg", nargs="?")
    a = parser.parse_args()
    op, x = a.action, a.arg
    if op != "menu" and not x:
        parser.error("missing file, unit ID or user approval text")
    if op == "intake":
        return intake(Path(x))
    if op == "menu":
        return menu()
    if op == "select":
        return select(x)
    if op == "approve":
        need(x and x.strip(), "record user's explicit batch instruction")
        s = read(PLAN)
        write(GATE, {"digest": passed(s["sample"]), "user": x})
        return
    if op == "seal":
        obj, h, qa = proof(x)
        write(qa / "snapshot.json", dict(**obj, digest=h))
        print(h)
    elif op == "status":
        print("PASS", passed(x))
    elif op == "pack":
        passed(x)
        s, _p, _u, _src, out, qa = job(x)
        dest = Path("packages") / (x.replace("/", "-") + ".zip")
        dest.parent.mkdir(exist_ok=True)
        with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
            for name in snapshot(out):
                z.write(out / name, name)
            z.write(qa / "review.json", "qa/review.json")
            z.writestr("qa/manifest.json", json.dumps(proof(x)[0], indent=2))
        with zipfile.ZipFile(dest) as z:
            need(z.testzip() is None, "bad archive")
        print(dest, digest(dest.read_bytes()))
    else:
        args = job(x)
        if op == "check":
            print("eligible", x, args[0]["formats"])
        else:
            from render import build

            build(x, *args)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, TypeError) as e:
        raise SystemExit(f"STOP: {e}")
