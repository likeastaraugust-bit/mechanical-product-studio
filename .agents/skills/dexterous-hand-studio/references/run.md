# 运行与交接

先用 CATALOG 指定名录绝对路径。S 指向本技能根目录，P 为 Python 3.12。不要更改原始文件。安装后的本机可复用独立缓存。在其他设备按需创建环境。名录转换和流程检查仅需标准库，Excel 另需 openpyxl。环境缺失才执行下列安装注释。

~~~bash
# 从项目根目录运行，先记录技能目录，再进入独立工作批次
S="$PWD/.agents/skills/dexterous-hand-studio"
P="$PWD/.venv/bin/python"
test -f "$S/scripts/flow.py" || exit 1
# 将 BATCH 设置为该项目的一个新批次，名录用绝对路径
BATCH="${BATCH:-$PWD/work/dh16-batch-01}"
mkdir -p "$BATCH" && cd "$BATCH" || exit 1
R="$HOME/.cache/dexterous-hand-studio"
if [ ! -x "$P" ]; then P="$R/py312/bin/python"; fi
F="$S/scripts/flow.py"
export ARM_DWG_CACHE="$R/dwgtool"
# uv venv --python 3.12 "$R/py312"
# uv pip install --python "$P" -r "$S/scripts/requirements.txt"
# 没有本地 Chrome 时，为 Playwright 准备 Chromium
# "$P" -m playwright install chromium
"$P" "$F" intake "$CATALOG"
~~~

- 支持第一行含 产品名称/名称/name 或 型号/model 的 XLSX、CSV、TSV，以及每行一款的 TXT/MD。工作簿单独核对隐藏页、前导零、合并表头和公式值。复杂表格先整理为标准 CSV。PDF、扫描件、网页用可用的阅读、OCR 或浏览工具核实后提取到 CSV，逐行保留原文件/页/链接、版本、证据，核对原文与总数。涉及公开补充时仅查询缺口。禁止在工作目录运行来历不明的脚本。
- intake 生成 catalog.json，保留原始行和输入摘要。根据证据对每个产品填 scores 三个 0–5 整数，依次为资料、展示、开发。参考权重 50%、25%、25%。无证据为 0，只有外形为 1–2，部分接口可核为 3，关键资料完整为 4，有交叉核对为 5。展示和开发分别评装配层次、可讲述性及接口可改性，给出理由。优先用户业务目标。每行填 reason、sources（出处字符串数组）、gaps、effort（按件数、缺口、复杂度估计，区分机器耗时和人时）。无合适对象保留空 units，说明原因。
- 每个 units 子项形如 {"id":"index_finger","name":"食指总成","parts":"建模…；动画…；详图…；候选…","recommend":true,"pilot":true}。仅将一套完整总成标为 pilot。所有 ID 用英文、数字、下划线或短横线，字母数字开头。用户要调整总成内具体零件时，先更新 parts、范围和估计，再锁定。formats 为预选格式数组，使用 interactive、autoplay、mp4、step、stl、urdf、fcstd、dxf、dwg、pdf、lesson、bom、report 中适用项。选择 DWG 时确认有可用写入与读回工具。
- 执行 menu 后打开 choose.html。公开前检查名称、型号、推荐理由、可见来源和备注中是否含内部信息。选择表按总成勾选，格式全批共享，不能一次选多个样件。把用户选择存为 selection.json，例如 {"sample":"P001/index_finger","products":[{"id":"P001","units":[{"id":"index_finger"}]}],"formats":["interactive","pdf","bom"]}。确认模型、总成、具体件和格式完全匹配再 select。新版重开目录，旧批准不得复制。

~~~bash
"$P" "$F" menu
"$P" "$F" select selection.json
U=P001/index_finger
"$P" "$F" check "$U"
# 在 source/$U 实际制作。先看 production.md
"$P" "$F" build "$U"
"$P" "$F" seal "$U"
# 独立评审按 review.md 写入 qa/$U/review.json
"$P" "$F" status "$U"
"$P" "$F" pack "$U"
~~~

build 仅在输入就绪、符合范围、检查通过后替换 out/$U，旧版留在 history。seal 生成 qa/$U/snapshot.json。pack 生成各自的 packages 压缩包，源数据含私有资料时保持本地，按本批许可和选项另附可交付源码。若浏览器无法下载 selection.json，直接代填用户选择。最终批量索引注明每个单元的状态、缺口和归档位置。

**样件交给用户查看后停下。** 收到明确批量批准时，以用户原话作为 approve 的唯一参数。此命令不运行生产。随后为其余单元逐个 check、制作、build、seal、独立评审、status、pack。脚本以范围、来源、成果和审阅文件的摘要检测变更，无法鉴定批准人的身份。不要用任何自动回复代填。若范围改变，保留历史并为新范围重新走选样流程。

## 通用检查与附加格式

在批次目录运行 `"$P" "$S/scripts/quality.py" part.step trial.stl facts.json`。可只传一项。STEP 读回全部根、实体与外廓。STL 按毫米检查闭合、绕序与正体积，自交、切片和材料需另查。图纸以实体精确外廓核对轴向投影，偏差大于 0.025 mm 时检查制图方位，保留变换和重算记录。

材料追溯文件采用 JSON 数组，例如 `[{"id":"K1","required":["材料","热处理"],"facts":{"材料":[{"source":"设计表 V1 行 3","basis":"设计","value":"40Cr"}]}}]`。basis 可用资料、模型、设计、实测。issues 非空时保留冲突，暂停对应制造结论。用 original 和 repair 给出不同文件的路径，仅将修复件列为候选，另查局部曲面与图纸。

stl 和 urdf 只接入已制作文件。按 assembly.json 的 prepared 填写，例如 `{"stl":["print/K1.stl"],"urdf":["robot/unit.urdf","robot/left/link.stl","robot/right/link.stl"]}`。URDF 清单保留相对目录，明确包含全部网格与纹理。将包引用在副本中改成可离线解析的相对路径后再封存。关节限位和轨迹另行核验。
