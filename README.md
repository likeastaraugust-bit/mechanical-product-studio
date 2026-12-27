# Mechanical Product Studio

**从产品资料选出一套总成，在 Codex 中完成建模、拆装演示和出图。** 仓库包含三个项目级 Skill。机械臂工作流关注安装面、孔组和紧固顺序，灵巧手工作流关注关节运动、驱动和传动。人形机器人工作流关注整机配置、跨系统接口和运动核验。三者都先交一套样件，等你看过并明确批准后再做整批。

[上手指南](#使用方法) · [工作室首页](index.html) · [机械臂工作流](workflows.html?line=arm) · [灵巧手工作流](workflows.html?line=hand) · [人形机器人工作流](workflows.html?line=robot) · [案例库](gallery.html) · [资源中心](resources.html)

| [SO-101 主从臂](studio.html) | [DH16 五指右手](hand.html) | [J1 食指同轴关节](joint.html) | [RP1 人形机器人](robot.html) |
|---|---|---|---|
| ![从臂爆炸图与零件对应关系](examples/so101/process/images/exploded.png) | ![R2 手背的六套驱动](examples/dh16/v2/cover.jpg) | ![J1 的电机、减速与输出结构](examples/dh16/j1/cover.jpg) | ![RP1 整机运动链示意](examples/rp1/body/web/cover.jpg) |
| [图文实战](examples/so101/process/README.md) · [模型与图集](examples/so101/results/README.md) | [结构与改参](examples/dh16/README.md) · [六路驱动评审](examples/dh16/v2/engineering.md) | [整手与剖面同步演示](examples/dh16/j1/index.html#hand) · [接口与复核](examples/dh16/j1/README.md) | [整机工作流](examples/rp1/whole.md) · [腕部实战](examples/rp1/guide.md) |

## 使用方法

克隆或下载完整仓库，保留隐藏目录 `.agents/`，用 Codex 打开可信的仓库根目录。提供产品名录、CAD、装配资料或设计目标，按任务选择一个 Skill。无需安装同名全局副本。

**机械臂、普通夹爪、臂侧法兰及改装件**　[Skill 源文件](.agents/skills/mechanical-product-studio/SKILL.md) · [执行与环境](.agents/skills/mechanical-product-studio/references/run.md) · [制作要求](.agents/skills/mechanical-product-studio/references/production.md) · [独立评审规则](.agents/skills/mechanical-product-studio/references/review.md)

~~~text
$mechanical-product-studio 先看我给的名录和模型，推荐值得做的机械臂及配件。
列出要建模、做动画和出图的零件，让我勾选交付项。
先用一个完整的腕部总成试做，给我看样件并等我批准后再做整批。
~~~

**多指灵巧手、指节、掌架、手背驱动和关节模组**　[Skill 源文件](.agents/skills/dexterous-hand-studio/SKILL.md) · [执行与环境](.agents/skills/dexterous-hand-studio/references/run.md) · [参数化样件](.agents/skills/dexterous-hand-studio/references/hand.md) · [手背驱动](.agents/skills/dexterous-hand-studio/references/drive.md) · [独立评审规则](.agents/skills/dexterous-hand-studio/references/review.md)

~~~text
$dexterous-hand-studio 把 examples/dh16/sample/right.json 复制到新批次。
只将食指近节轴距从 39 mm 改到 41 mm，保留原版。
重建 STEP 和 URDF，对比两版对指间隙、干涉检查和图号变化。
~~~

**人形整机、上下肢、腕端集成与运动**　[Skill 源文件](.agents/skills/humanoid-robot-studio/SKILL.md) · [导入与独立练习](.agents/skills/humanoid-robot-studio/references/import.md) · [实战复建](examples/rp1/README.md) · [同步与维护](docs/adding-workflows.md)

~~~text
$humanoid-robot-studio 先按型号和版本盘点我的整机资料。
用 RP1 的 R42 样件演示快换。复制一版，把 A03 沉座改深 0.2 mm。
核对装配、图纸、螺钉伸入量及换手动作，保留原版，给我看样后再启动批量。
~~~

**整臂配手时**，分别保存臂侧法兰和手侧腕部的模型、清单与评审记录。先约定单位、安装基准和坐标变换，再核对定位止口、孔组、紧固件、线束出口和运动空间。本仓库的 SO-101 与 DH16 各自独立，尚未验证二者能否直接连接或满足负载要求。

![选定范围后先交一套样件，通过独立评审并经用户批准后才做整批](site/workflow.svg)

| 阶段 | 输入与动作 | 可以检查的结果 |
|---|---|---|
| 01 选品 | 优先读本地文件，按型号和版次查缺补漏 | 推荐清单、资料缺口、工作量和选定范围 |
| 02 建模 | 对照 STEP、图纸、接口和转轴 | 带实例号的装配模型、零件与 BOM |
| 03 拆装 | 梳理约束、运动方向和先后次序 | 交互 HTML、自动演示或 MP4 |
| 04 出图 | 核对同版模型、尺寸与技术要求 | 按需生成 PDF、DXF、DWG 2018、FreeCAD 等成果 |
| 05 复审 | 独立读回、返修、核对文件摘要 | 样件包、评审记录和实物待测项 |

照片和型号无法证实的内部结构、公差或载荷须标明示意、待测或暂停。基础生成器处理已定位的 STEP 实例、参考图和直线分步拆装。复杂运动与工程详图按项目补充。不同任务使用独立批次目录，私有输入、未评审图纸和审批记录留在本地。

## 案例与本地预览

解压后打开根目录的 `index.html`，保留原目录结构。GitHub 文件预览会显示 HTML 源码。三维工作台需要支持 WebGL 2 的浏览器，查看图册和视频无需安装 CAD。

- **SO-101**　[两颗螺母，带你走完 SO-101 建模与出图](examples/so101/process/README.md)记录装配顺序、改参试验、孔位误差和图框误拟合。全臂 R1 用于教学。末端 I1 覆盖 001、004、004P、A04、A04P，提供修正后的 CAD。可直接打开[装配台](examples/so101/results/arm/index.html)或[工业图册](examples/so101/results/industrial/SO101-工业图册-I1.pdf)。
- **DH16 R1 与 R2**　[R1](examples/dh16/sample/output/index.html)是无驱动的原创右手，含 33 个实例、16 个转动关节。[R2](examples/dh16/v2/index.html)增加手背驱动舱，六路输入联动 16 个指关节。机组为选型包络，绳路为原理示意。可从[食指改参记录](examples/dh16/sample/README.md)复查指尖间隙。
- **DH16-J1**　这是灵巧手工作流下的独立改装。它在食指根部布置同轴模组，固定端连接耳座，输出法兰带动近节。只有这一轴主动，演示范围为 0°–75°。在[齿轮视图](examples/dh16/j1/index.html#gear)将指根停在 30°，可对照转子的 120°。J1 与 R2 分别使用各自的驱动方案、接口图和评审记录。
- **RP1 人形机器人**　[整机专题](robot.html)提供 28 轴调节、分级拆装、双足步态、双臂插轴和自动导览。默认外观为项目示意，点击“载入上游外观”可直接读取原版网格。另见[140 页分件资料](examples/rp1/factory/web/index.html)、[G9 与双臂工位](examples/rp1/labs/web/index.html)和[R42 腕部复建](examples/rp1/README.md)。既有样件审阅只覆盖各自范围。

上述资料用于数字评审。离散姿态检查仅覆盖已取样位置。实物装配、承载、温升和控制仍需另行验证，不能据此直接投产或驱动实机。

### 重建样件

使用 Python 3.12，按任务准备[机械臂依赖](.agents/skills/mechanical-product-studio/scripts/requirements.txt)、[灵巧手依赖](.agents/skills/dexterous-hand-studio/scripts/requirements.txt)或[人形机器人依赖](.agents/skills/humanoid-robot-studio/scripts/requirements.txt)。按交付范围准备浏览器、FreeCAD、FFmpeg 和转换工具。内置 DWG 适配器面向 Apple Silicon macOS，其他平台需单独验证转换链。

灵巧手 Skill 内置 [R1 参数](.agents/skills/dexterous-hand-studio/assets/right.json)。复现 R2 时保留 [DH16 示例目录](examples/dh16/README.md)。J1 有独立的几何基准、脚本和依赖，按 [J1 说明](examples/dh16/j1/README.md)在副本中重建。新版本需重新评审。

## 维护站点

在仓库根目录使用 Python 3.12 标准库，构建站点无需 CAD 环境。工作流、专题、资源和发布范围见[站点目录](site/catalog.json)。扩展时请读[新增工作流与案例](docs/adding-workflows.md)。

~~~sh
python3 -B site/build.py --check
python3 -B site/build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
~~~

`--check` 会重新生成页面并校验临时发布包，不替换 `_site/`。常规构建通过后将站点写入 `_site/`。启动本地服务后访问[本地预览](http://127.0.0.1:8000/)。构建会核对站内链接、图纸摘要和 ZIP 完整性。单独查看 SO-101 证据统计可运行 `python3 -B site/stats.py`。GitHub Pages 工作流由维护者手动触发。

## 许可证

[项目原创部分 MIT](LICENSE) · [DH16 许可](examples/dh16/LICENSE) · [J1 许可](examples/dh16/j1/LICENSE) · [来源、改动与第三方许可](NOTICE.md)。SO-101 上游模型及相关衍生成果适用 [Apache-2.0](LICENSES/SO-ARM100.txt)。RP1 原厂机械资料与衍生硬件保留 [CERN-OHL-W-2.0](examples/rp1/source/LICENSE)，详见[来源与改动](examples/rp1/NOTICE.md)。分享案例和衍生文件时请同时保留相应的来源、许可与改动说明。
