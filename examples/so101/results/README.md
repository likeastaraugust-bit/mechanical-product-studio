# SO-101 展示样板

在检出的仓库内打开[工作室首页](../../../index.html)。HTML 交互依赖同目录资源，请保留目录结构。以下是两台机械臂的公开资料复原结果。演示动作仅用于读图和装配分析。

## 三维样板

[全臂自动演示](arm/SO101-3D自动演示.html) · [交互装配台](arm/index.html) · [视频](arm/SO101-装拆与联动.mp4) · [改进板拆装](mount/index.html)

## 图纸

- [工业图册 I1](industrial/SO101-工业图册-I1.pdf) · [交互读图](industrial/离线看图.html) · [按图号获取 STEP、DWG 和 PDF](industrial/00-看图说明.md)
- [全臂教学图册 R1](arm/SO101-工程图册.pdf) · [装配与读图指南](arm/manual/装配与读图指南.pdf)

图号 001、004、A04 以 I1 图纸复核，004P 与 A04P 配套使用。旧版可编辑 CAD 未发布。候选螺钉不计入已确认采购。螺纹包络、工具空间、孔组公差及实物载荷仍待核实。

## 模型与说明

- [主臂 STEP](models/leader.zip) · [从臂 STEP](models/follower.zip) · [两台试装总成 STEP](models/fit.zip)
- [试装板 A、B 和双孔试片](models/trial.zip) · [四套 URDF 与相对网格](models/urdf.zip)
- [制作攻略](../process/README.md) · [统计汇总](../process/statistics.json) · [来源与许可](../../../NOTICE.md)

所有链接均为相对路径。官方模型和衍生数据保留 Apache-2.0 授权，项目修改详见来源说明。URDF 未标定动力学与控制，不用于驱动实机。
