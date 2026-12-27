"""Rebuild the portable RP1 classroom from public measurements and original shapes."""

import json
from illustration import HERE, WEB, build, model


def read(name):
    return (HERE / name).read_text(encoding="utf-8")


def run():
    assets = HERE.parents[3] / ".agents/skills/humanoid-robot-studio/assets"
    vendor = (assets / "vendor.min.js").read_text()
    for f in ["three.txt", "fflate.txt"]:
        vendor += "\n/*" + (assets / f).read_text() + "*/\n"
    payload = dict(
        MODEL=model,
        MOT=json.loads((WEB / "data/motion.json").read_text()),
        SURF=build(),
        VISUALS=json.loads((WEB / "data/visuals.json").read_text()),
    )
    data = "\n".join(
        "const "
        + k
        + "="
        + json.dumps(v, ensure_ascii=False, separators=(",", ":"))
        + ";"
        for k, v in payload.items()
    )
    code = "\n".join(read(n + ".js") for n in ["scene", "tour", "ui", "original"])
    html = read("view.html").replace(
        "__SCENE__",
        "<script>" + vendor + "</script><script>" + data + "\n" + code + "</script>",
    )
    (WEB / "index.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    run()
