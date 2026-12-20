# Mechanical Product Studio

**把机械臂及配件名录转化为可检查的三维样件、拆装动画和设计图纸。** 在 Codex 中使用这套项目级 Skill。先做一个功能总成，逐件评审后交给你查看，再决定是否批量制作。

[上手指南](#使用方法) · [SO-101 图文实战](examples/so101/process/README.md) · [模型与图集](examples/so101/results/README.md) · [Skill 源文件](.agents/skills/mechanical-product-studio/SKILL.md)

![从选品、建模、拆装和出图到独立评审，先交样件再批准批量](site/workflow.svg)

在本地打开[技能原理](index.html)可展开 23 个文件并查看对应步骤。[SO-101 专题](studio.html)可直接操作三维装配台。[资源中心](resources.html)提供调用示例、使用文档、图册和模型。

## 使用方法

克隆或下载本仓库，保留隐藏目录 `.agents/`。在 Codex 中打开可信的项目根目录，提供产品名录或已有 CAD、装配资料和目标，发送下面这段话。

~~~text
$mechanical-product-studio 先看我给的名录和模型，推荐值得做的机械臂及配件。
列出要建模、做动画和出图的零件，让我勾选交付项。
先用一个完整的腕部总成试做，给我看样件并等我批准后再做整批。
~~~

|阶段|输入与动作|可以检查的结果|
|---|---|---|
|01 选品|优先读本地文件，查缺补漏，区分型号|推荐清单、证据缺口、工作量和样件范围|
|02 建模|从 STEP、图纸和可核实的接口复原|带实例号的装配模型、试装件与 BOM|
|03 拆装|梳理约束、方向和先后次序|交互 HTML、自动演示、MP4|
|04 出图|对照同版模型，补齐尺寸与技术要求|PDF、DXF、DWG 2018、FreeCAD 等选定成果|
|05 复审|独立检查、返修、核对文件摘要|样件包和评审记录。用户看过并批准后才做整批|

不同产品需要按证据完成专用建模、路径和技术标注。照片或型号无法证明隐藏结构、公差和载荷时，明确标注示意、待测或暂停项。内置生成器适用于对齐的 STEP 实例、基础参考图和直线分步拆装，复杂运动与工程详图在项目中补充。

- [执行与环境](.agents/skills/mechanical-product-studio/references/run.md) · [制作要求](.agents/skills/mechanical-product-studio/references/production.md) · [独立评审规则](.agents/skills/mechanical-product-studio/references/review.md)
- 使用 Python 3.12，依赖见 [requirements.txt](.agents/skills/mechanical-product-studio/scripts/requirements.txt)。按交付范围准备浏览器、FreeCAD、FFmpeg 和转换工具。内置 DWG 适配器面向 Apple Silicon macOS，其他平台需单独验证转换链。
- 使用方维护单独的任务批次，避免把私有输入、未评审图纸或审批记录提交到公开仓库。项目级 Skill 不要求安装同名全局副本。

## 案例与本地预览

下载后用浏览器打开根目录的 `index.html`。在 GitHub 文件列表中点击 HTML 会显示源码。三维工作台需要支持 WebGL2 的浏览器，查看图册和视频无需安装 CAD 软件。

![爆炸图、装配次序和零件对应关系](examples/so101/process/images/exploded.png)

[两颗螺母，带你走完 SO-101 建模与出图](examples/so101/process/README.md) 记录了装配顺序、改参试验、孔位误差和 CAD 图框误拟合等问题。教程、配图、统计与证据集中在 `examples/so101/process/`，交互成品与下载集中在 `examples/so101/results/`。

全臂 R1 用于学习。末端工业版 I1 覆盖 001、004、004P、A04、A04P。对应旧 CAD 存在图框误拟合，本仓库提供修正后的末端 CAD。结论限数字复核，未完成实物试装和生产放行。

## 维护站点

在仓库根目录使用 Python 3.12 标准库。网页内容直接使用仓库内的案例素材，构建无需安装 CAD。

~~~sh
python3 -B site/stats.py
python3 -B site/build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
~~~

浏览器访问 [本地预览](http://127.0.0.1:8000/)。构建时检查技能目录、统计、压缩包和 HTML 链接，站点输出在 `_site/`。增加或删除技能文件时，同步修改 site/app.js 的目录、首页文件数和 site/build.py 的校验数量。调整攻略时维护 Markdown，再运行构建。GitHub Pages 工作流仅接受手动触发，推送本身不会部署网站。

## 许可证

[原创部分 MIT](LICENSE) · [SO-101 上游 Apache-2.0 与其他组件说明](NOTICE.md)。分享案例及衍生文件时请同时保留来源、许可和改动说明。
