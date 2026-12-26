# Dexterous Hand Studio

用 Codex 从产品资料选定一套灵巧手样件，建立分件 CAD、关节树、可交互拆装和二维图，再检查模型与图纸是否一致。仓库包含一套可以改参数重新生成的 DH16 五指右手。

[仓库首页](../../README.md) · [DH16 专题](../../hand.html) · [Skill 入口](../../.agents/skills/dexterous-hand-studio/SKILL.md) · [六路驱动设计](v2/engineering.md) · [1080p 演示](v2/demo.mp4) · [图文实战](sample/README.md) · [原版零件图](sample/output/atlas.pdf) · [下载完整项目](https://github.com/likeastaraugust-bit/mechanical-product-studio/archive/refs/heads/main.zip)

## J1 · 食指同轴关节

[J1 装配台](j1/index.html) · [观察方法与参数化重建](j1/README.md) · [模组 STEP](j1/J1-module.step) · [装手总成 STEP](j1/DH16-J1.step)

J1 在原手食指根部加入同轴关节模组。可单独查看行星齿轮啮合、模组分解、食指屈伸及装手路径。该改装与 R2 手背绳驱各自独立，参数、依赖和检查记录见 `examples/dh16/j1/`。

## R2 · 六路驱动数字样件

![手背舱内的六套驱动与可拆压盖](v2/cover.jpg)

解压后打开 [R2 装配台](v2/index.html)（`examples/dh16/v2/index.html`），也可从仓库根目录的 `hand.html` 进入专题。交互页内嵌三维网格和渲染引擎，可离线运行。将其余文件一起保留，便于打开图纸、视频与 CAD。GitHub 的文件预览只显示 HTML 源码。

1. 点 **驱动舱拆装**，拖动进度条看压盖、模组和支承的先后关系。**驱动回装** 沿同一路径倒放。**电机特写** 单独拆开食指模组。
2. 点 **透视走线**，选择 **04 食指**，对照卷线轮转角和收线量。青色表示屈曲，紫色表示对掌，橙色表示回位。再点同一路恢复全部。走线、导向和回位为原理示意，未计入 CAD 和采购量。
3. 点 **食指装销** 逐步对孔。**对指特写** 显示末节之间的最近距离。捏笔和环杯仅演示接近，末端留有间隙。点选实例可打开对应参考图。

| 资料 | 可复查的内容 |
|---|---|
| [总装 STEP](v2/DH16-R2.step) · [实例 BOM](v2/BOM.csv) · [URDF 与 STL](v2/robot.zip) | 原手 33 件加 66 个驱动舱实体。六路输入联动 16 个指关节、6 根芯轴和 6 个卷线轮 |
| [三页 A3 驱动图](v2/drive.pdf) · [接口 DXF 2018](v2/interfaces.dxf) · [选型与试验次序](v2/engineering.md) | 候选机组外形、卷轮受力、轴端与电气缺口。控制板外置 |
| [收纳](v2/drive-check.json) · [背舱拆解](v2/sequence-check.json) · [食指装销](v2/pin-check.json) · [手势与接近](v2/pose-check.json) | 标称实体抽样。六条动作路径共 78 帧，背舱 61 帧，孤立食指装配 1,021 个位置 |
| [独立复算](v2/audit.json) · [复现流程](../../.agents/skills/dexterous-hand-studio/references/drive.md) | 读回 STEP、URDF、STL 和图纸，由六个输入复算目标姿态 |

候选机组按 Ø10 × 51 mm 进行空间布置。减速器与内侧支承之间仅余 1.2 mm，轴端与联接仍须核实。没有实物试装、带载抓取或温升结论。请勿直接按此图采购、加工或驱动实机。

## R1 · 无驱动结构基线

| 张开 | 拇食对指 | 爆炸分解 |
|---|---|---|
| ![张开](sample/open.png) | ![对指](sample/pinch.png) | ![分解](sample/explode.png) |

### 查看原版样件

下载并解压仓库，打开 [R1 装配台](sample/output/index.html)（`examples/dh16/sample/output/index.html`）即可离线旋转模型、切换张开、握拳、对指与指向，按层装配，点击任一实例查图。3D 需要 WebGL2。GitHub 文件浏览器显示 HTML 源码。Chrome 离线打开 STEP 有时会显示文本，可右键另存或从 `examples/dh16/sample/output/parts/` 目录直接取用。

| 想做什么 | 文件 |
|---|---|
| 二次开发 | [原版整手 STEP](sample/output/hand.step) · [分件 STEP 与 STL](sample/output/parts) · [FreeCAD 实体](sample/output/hand.FCStd) |
| 对照接口 | [15 套 DWG 2018、DXF 和 PDF](sample/cad.zip) · [按图号查看](sample/output/drawings) · [实例 BOM](sample/output/BOM.csv) |
| 看运动学 | [URDF 连同相对路径网格](sample/robot.zip) · [关节与姿态](sample/output/kinematics.json) · [原版视频](sample/output/demo.mp4) |
| 检查结果 | [49 个姿态](sample/output/verification.json) · [图纸读回](sample/output/sheets.json) · [独立审图](sample/drawing-review.json) · [改参试验](sample/skill-review.json) |

## 在 Codex 使用

保留隐藏目录 `.agents`，用 Codex 打开仓库根目录。使用 `$dexterous-hand-studio` 处理手部任务，机械臂和普通夹爪由 `$mechanical-product-studio` 处理。

~~~text
$dexterous-hand-studio 把 examples/dh16/sample/right.json 复制到新批次，食指近节加长 2 mm。
重建 STEP 和 URDF，检查指尖距离与干涉，列出图号变化。
~~~

~~~text
$dexterous-hand-studio 读取我的灵巧手产品清单，按型号和左右手分组。
推荐一套可验证对掌的总成，让我选动画、图纸与模型。试做通过后等我确认整批范围。
~~~

## 命令行重建 R1

在项目根目录执行。已有 Python 3.12 虚拟环境时可跳过创建步骤，复用前按手部依赖清单补齐所需包。已验证环境为 macOS Apple Silicon、Python 3.12 和 Chrome。未安装 Chrome 时用 Playwright 安装 Chromium。

~~~sh
python3.12 -m venv .venv
P=.venv/bin/python
S=.agents/skills/dexterous-hand-studio/scripts
C=examples/dh16/sample/right.json
O=work/dh16-right-01
"$P" -m pip install -r "$S/requirements.txt"
# 仅在无本地 Chrome 时执行下一行
# "$P" -m playwright install chromium
"$P" "$S/hand.py" "$C" "$O"
"$P" "$S/check_hand.py" "$C" "$O" 12
"$P" "$S/atlas.py" "$C" "$O"
"$P" "$S/film.py" "$O"
~~~

另选新目录生成变体。安装 FreeCAD 后给 hand.py 增加 `--freecad`。生成 DWG 时给 atlas.py 增加 `--dwg`，内置桥接针对 Apple Silicon，依赖本地开发工具。详见[样件参数与依赖](../../.agents/skills/dexterous-hand-studio/references/hand.md)、[批次流程](../../.agents/skills/dexterous-hand-studio/references/run.md)和[制作要求](../../.agents/skills/dexterous-hand-studio/references/production.md)。

DH16 参考了智元公开的模块化手指与对掌构型，以及小鹏 IRON 的拟人设计方向。全部尺寸、结构细节与运动角度由本项目自行定义。16 个转动副代表数字运动学模型。R1 只含手部结构。R2 增加候选驱动总成与运动学联动，尚无完整绳路、销轴防脱、触觉或闭环控制。图册只供设计评审，实物与加工要求待验证。[MIT](LICENSE) · [来源与第三方许可](NOTICE.md)
