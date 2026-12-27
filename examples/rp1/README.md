# R42 腕部快换｜从一处干涉读懂腕端总成

先打开工程包根目录的 index.html。解压后保持目录结构，离线使用支持 WebGL 2 的浏览器。图册和同号 DXF 在 batch/out/P001/R42 内。原厂的两个腕端件与项目的旋锁试配分开显示。

## 用三分钟看样

1. 在“原件”切换 M000330 与 M000331。孔中心相距 42 mm，但孔径不同。两个孔位不足以证明螺纹、有效旋合或承载能力。
2. 打开“A02 平盖”，看右孔下方红色重叠区。切换同视角的“A03 沉座”。前者是直径 5.5 mm、高 3 mm 的圆柱头包络，后者采用带六角凹槽的候选件。比较的是两种局部试配，不能据此认定原厂有缺陷。
3. 打开“拆装”逐步看 19 个安装实例，倒放复装。再看“换手”，先绕 Z 轴转 −45°，再提 26 mm。工程模式可挑选 12 个已查姿态，抽查不能覆盖连续路径。
4. 搜索 A03，核对 STEP、图册第 2 页与 DXF，并与 BOM 对照。A02 只保留作对照。紧固件仅作包络，采购量未确认。A03.stl 仅供试形，按毫米导入，沉座朝上。详见配套 report.md。

## 独立复建

在工程包根目录使用 Python 3.12。依赖与浏览器需预先安装，中文字体建议苹方或 Noto Sans CJK SC。查看已有工作台和图纸无需安装这些工具。

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r skills/humanoid-robot-studio/scripts/requirements.txt
python -m playwright install chromium
python -B examples/rp1/verify.py
python -B examples/rp1/verify.py --environment
python -B examples/rp1/rebuild.py --out ../replay
python -B examples/rp1/verify.py --compare batch ../replay
python -B examples/rp1/rebuild.py --out ../deeper --depth 3.4
python -B examples/rp1/verify.py --compare batch ../deeper
~~~

仓库开发时，安装路径为 .agents/skills/humanoid-robot-studio/scripts/requirements.txt。在仓库根执行相同的 rebuild.py，默认读取仓库内的技能。无参数 verify.py 专用于解压包，仓库对照时把 batch 换成实际批次路径。输出目录必须尚不存在。自检通过后在 out/P001/R42 打开 index.html，复建件须独立复审。verify.py 比较实体的位置与体积、线性尺寸、页数、工作台关键帧和采样结果。导出时间与内部编号可变，不以字节完全相同代替工程复核。

## 改深 0.2 mm 会影响什么

| 复核项 | 基准 | 改深试验 |
|---|---|---|
| A03 沉座深度 | 3.20 mm | 3.40 mm |
| 螺钉头退入 | 0.20 mm | 0.40 mm |
| 盖板剩余厚度 | 2.80 mm | 2.60 mm |
| 候选伸入固定件 | 5.20 mm | 5.40 mm |
| A03 体积 | 18790.4531 mm³ | 18782.0085 mm³ |

A03、U00、U01 和 R42 装配随之变化。A03 图纸、试形件、装配、清单、工作台都要刷新。改深后必须再核对孔底与有效旋合，不能仅按锁销避让选型。3.4 mm 试验不继承 3.2 mm 的评分。默认参数在 rebuild.py，演示范围 3 至 4 mm，建模在 tools/model.py 与 quickchange.py，出图在 drawings.py，交互由 viewer.py 和 viewer.html 构建。

## 验收边界

batch/qa/P001/R42 的 snapshot.json 和 review.json 只对应封存样件。正式交付目录为 batch/out，batch/source 包括 Q3 中间几何和生成材料，仅用于追溯，内部网页不用于浏览。未核实的载荷、螺纹、预紧、防松、防倒转、防坠、材料工艺及实物检验仍为待办，禁止带载或直接投产。图册按 A3 输出，浏览器纸张有舍入，以尺寸标注为准。实测平台为 Apple Silicon macOS 和 Chrome，未测 Windows、Linux、AutoCAD 或真机手机。

本版仅交腕部样件。RP1 原机及分件图、精密插轴、两级传动与双臂协同等待用户看样后批准。ORCA 作为历史关联参考。来源和改动详见 [NOTICE.md](NOTICE.md)。
