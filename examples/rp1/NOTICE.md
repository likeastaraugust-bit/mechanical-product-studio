# RP1 腕部快换的来源与改动

- RoboParty [RP1_hardware 固定版本](https://github.com/Roboparty/RP1_hardware/tree/69d03044283d72c5684c0963823eee5213069b10)。原始机械设计及其衍生硬件资料保留 [CERN-OHL-W-2.0](source/LICENSE) 与[上游分项声明](source/LICENSES.md)。[两份原件路径与 SHA-256](source/origin.json) 对应 7DOF 子目录。上游名称仅标明来源。
- 2026-12-28，Mechanical Product Studio contributors 增加局部坐标变换、Q3 旋锁、A02/A03 比较、紧固包络与 R42 装配，生成分件图、工作台、试形网格和核验记录。M000330 平移 +17 mm 用于试配，M000331 仅作参照。项目自定参数、试验和组合未经原厂签发。
- Q3 的换手动作受到 [Chase Bonfiglio / Logic Frame Co](https://github.com/chaseab/so101-toolchanger) 启发。未使用该项目的 CAD。未嵌入 RP1 整机运动网格、Duke 输入或商业软件。
- 原创工具与教学文字按根目录 LICENSE 授权。三维依赖的许可随技能 assets/three.txt 和 assets/fflate.txt 保留。转交衍生硬件时保留上游许可、改动记录和完整可修改源文件。配套工程包内 examples/rp1/source 保存原始两件和许可，tools 与 rebuild.py 提供重建源文件，batch/source/P001/R42 保存本版中间结果。单份浏览文件需配套工程包使用。

## 整机、分件与工位展示

- 2026-12-26 整理 RoboParty 原厂机械资料，按七轴双臂与运控头配置摘录物料、生成分件参考投影及索引，M000663 的六处端点引用单独记录在 [候选说明](factory/web/M000663.json)。2026-12-28 整合已有工作台、更新公开索引和交互。硬件资料适用上文的固定版本及其许可。[分件来源清单](factory/web/source-files.csv)与[上游原始发布](https://github.com/Roboparty/RP1_hardware/releases/tag/v0.1.1)供查原件。厂商文档与第三方资料保留原声明。
- [RoboParty 运动模型](https://github.com/Roboparty/rp1_description/tree/93cf6cd84316be6446e8f04e9013b4c0f6c40e45)提供关节轴、限位、零位和惯性参数。该版本未见独立再分发许可。仓库保留数值记录、网格文件名和校验摘要。默认外观由项目独立绘制，GLB、三视图、视频和预览仅使用自绘外观。上游 STL 仅在用户选择时由浏览器从原始来源或本机读取，不随页面打包。导览、动作轨迹与夹具示意为项目编制。原厂未验证演示姿态。
- G9、CELL、I1、P1 属于本项目设计。Q3 来源见前文。NIST 装配试验仅作思路参考。整机不含 ORCA 手部模型。工作台依赖 Three.js 和 fflate，浏览器脚本保留其声明。
