"""Build the static RP1 catalogue from the read-only 2026-12-26 archive."""
import csv
import hashlib
import json
from pathlib import Path
from urllib.parse import quote

from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[2] / "runs/robot/RP1-factory"
WEB = HERE / "web"
REV = "69d03044283d72c5684c0963823eee5213069b10"
RAW = f"https://raw.githubusercontent.com/Roboparty/RP1_hardware/{REV}/"
BOOK = "RP1-28DOF.pdf"
checks = dict(line.split("  ", 1)[::-1] for line in (SRC / "qa/checksums.sha256").read_text().splitlines())


def read(name):
    data = (SRC / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != checks[name]:
        raise ValueError(name)
    return data


def copy(name, target=None):
    (WEB / (target or Path(name).name)).write_bytes(read(name))


def table(name):
    return list(csv.DictReader(read(name).decode("utf-8-sig").splitlines()))


def export(name, rows):
    with (WEB / name).open("w", encoding="utf-8-sig", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)


(WEB / "thumbs").mkdir(parents=True, exist_ok=True)
for path in ("qa/summary.json", "qa/source-files.csv", "output/cylinders.csv",
             "sources/LICENSE", "sources/LICENSES.md", "output/" + BOOK):
    copy(path)
copy("qa/parts/M000663.json", "M000663.json")
source = {row["路径"]: row for row in table("qa/source-files.csv")}
catalog = {r["id"]: r for r in json.loads(read("qa/catalog.json")) if r["qty"]}


def raw(path):
    if not path:
        return ""
    rel = quote(path.removeprefix("sources/"))
    assert source[path]["官方固定版本"] == f"https://github.com/Roboparty/RP1_hardware/blob/{REV}/{rel}"
    data = read(path)
    assert hashlib.sha256(data).hexdigest() == source[path]["SHA-256"]
    return RAW + rel


rows = table("output/parts.csv")
held = [r for r in rows if r["审查"] == "隔离"]
assert held == table("output/held.csv") and len(held) == 24
assert len(catalog) == len(rows) == 142 and sum(int(r["用量"]) for r in rows) == 201
book = PdfReader(WEB / BOOK)
page = 0
for r in rows:
    item = catalog[r["料号"]]
    code = item["code"]
    assert item["qty"] == int(r["用量"]) and item["step"] == r["原始STEP"]
    if r["PDF"]:
        assert code in book.pages[page].extract_text()
        page += 1
        copy(f"output/thumbs/{code}.png", f"thumbs/{code}.png")
        assert json.loads(read(f"qa/parts/{code}.json"))["sha256"] == source[item["step"]]["SHA-256"]
    else:
        assert code in ("A000018", "A000019")
    for field in ("DXF", "PDF", "STL", "几何记录", "源路径", "修复候选"):
        del r[field]
    r["图册页"] = page if item["step"] else ""
    r["原始STEP"] = raw(item["step"])
    r["STEP摘要"] = source[item["step"]]["SHA-256"] if item["step"] else ""
    r["CMF图"] = raw(r["CMF图"])
    r["加工表"] = raw(item["bom"])
    r["整机表"] = raw(item["system"])
    r["CMF表"] = raw(item["cmf"]) if r["CMF行"] else ""
assert page == len(book.pages) == 140
export("parts.csv", rows)
export("held.csv", held)
(WEB / "parts.js").write_text("const parts = " + json.dumps(rows, ensure_ascii=False, indent=1) + ";\n")
(WEB / "book.sha256").write_text(checks["output/" + BOOK] + "  " + BOOK + "\n")
print(f"{page} sheets, {len(rows)} parts, {len(held)} held")
