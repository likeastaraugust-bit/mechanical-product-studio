# 来源、改动与许可范围

Mechanical Product Studio contributors 对有权许可的原创 Skill、网站、教程文字和独立设计采用 [MIT](LICENSE)。灵巧手项目保留 Dexterous Hand Studio contributors 与 Mechanical Product Studio contributors 的共同版权声明，详见 [DH16 许可](examples/dh16/LICENSE) 和 [J1 许可](examples/dh16/j1/LICENSE)。第三方作品保留各自的权利与条件。转发相关文件时请一并保留适用的许可、来源和改动说明。

## SO-101

- [TheRobotStudio / SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100/tree/141aea7bcac2744d92998e30268c413202a56f96)，固定版本 `141aea7bcac2744d92998e30268c413202a56f96`。[Apache License 2.0](LICENSES/SO-ARM100.txt) 适用于上游及本例中的衍生模型、工程视图与网格。请在转发时保留来源和修改说明。
- 本项目使用公开几何重新定位、组合并导出主从臂、简化紧固件和 URDF，增加试装板与试片，编排拆装和运动演示，生成视图、尺寸、读图说明及数字核验。公开展示副本修订了文件链接、版权提示及版本标记。R1 代表全臂教学，I1 代表末端工业样图。均为项目方制作，未经原厂签发。
- 下载的原始成果保留已核验的文件字节。数字模型不代表实物安全性、供应商公差或量产许可。批量使用前请核对实物、负载、紧固和工具空间。

## DH16 灵巧手

- 灵巧手技能、R1 结构样件、R2 手背驱动样件及其工具来自 Dexterous Hand Studio 仓库 `likeastaraugust-bit/dexterous-hand-studio` 的提交 `fe7d6594c5181234cbdbe31d90efb4b44b58ca6a`。本次整合将示例移入 `examples/dh16/`，保留独立的项目级 Skill，更新路径、工作流说明、示例入口和页面测试，并将 R1 基准参数随技能提供。
- DH16 的几何、尺寸、运动参数和演示为原创概念设计。智元的公开构型与小鹏 IRON 的拟人设计仅作方向参考，未使用两家厂商的 CAD、图纸、图片或控制软件。R2 根据鸣志公开目录参数绘制机组外形，连接、分段和支承为项目假设，未分发厂家 CAD，也未获得适配认证。厂商资料链接及通用脚本来源见 [DH16 来源说明](examples/dh16/NOTICE.md)。
- DH16 手腕与 SO-101 末端尚未进行联合装配验证。各示例的接口、运动范围和检查结论限对应版本。

## DH16-J1 同轴关节

J1 在 DH16 原创右手的基准几何上独立改装食指掌指关节。模组、改装掌架、耳座、接口和演示采用项目自行定义的参数，未采用公司内部图纸、零件或实测数据。参考件来自 DH16，行星机构计算的公开参考及重建步骤见 [J1 说明](examples/dh16/j1/README.md)。J1 与 R2 手背绳驱分别建模，不能互用验证结论。

本次整合更新 J1 交互页，使整手屈伸与电机剖面同步显示，并增加视图直达入口。原影片保留原有分镜。[工程评审记录](examples/dh16/j1/review.json)仅适用于列明的文件与版本，未覆盖网页和影片。电子件与轴承为简化示意，实物适配和带载性能待验证。

## RP1 腕部快换

RoboParty RP1.3.4 的 M000330 与 M000331 及相应硬件衍生资料保留 [CERN-OHL-W-2.0](examples/rp1/source/LICENSE)。详见[来源、改动与许可边界](examples/rp1/NOTICE.md)。[独立复建包](examples/rp1/RP1-R42.zip)提供两份原件、修改来源、参数和验证记录。转载硬件设计时请一并保留。

## 软件

页面及技能包含 [Three.js](LICENSES/three.txt) 与 [fflate](LICENSES/fflate.txt)，均为 MIT。DWG 转换脚本使用 [ACadSharp](LICENSES/ACadSharp.LICENSE.txt) 与 [CSUtilities](LICENSES/CSUtilities.LICENSE.txt)，均为 MIT，构建时调整了尺寸样式读写。独立调用的 [GNU LibreDWG](https://www.gnu.org/software/libredwg/) 按 GPL-3.0-or-later 分发，本库不包含其可执行文件。FreeCAD、浏览器、Python 包、FFmpeg、字体和其他本地工具由使用者按各自许可提供。
