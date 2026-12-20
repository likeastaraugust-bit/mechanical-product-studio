# SO101-016　扳机 / Trigger

R1　｜　公开资料复原　｜　设计评审与试验用　｜　未做实物验证

**L02 与 motor6 模型重叠 1.298 mm³。** Model overlap. Verify actual fit before use.

关联件为 014 / 015 / J6。同目录的 SO101-016.step 是配套几何，SHA-256 为 `e5f63da605172762306773cc447e1e83a8fcd77ae399bc83c8aa49d64899a055`。本文件、工程图、零件坐标和 STEP 应整套使用。若几何偏离或缺少文件，暂停试制并对照清单。

## 来源与差异

采用公开单件 STEP。装配位置按本项目校准 URDF，打印件材料暂选 PLA+，FDM 成形后冷却去支撑再做首件检验。图上尺寸来自模型，形位、工艺和检验要求为项目建议。不得把一般公差作为实际打印能力的证明。

本件没有采用从臂 v4 总装的同名实例校核，两种安装板和主从专用末端不能混装。


## 角度与约束

第一面 A 为 F0002 的 Z = 0 平面。第二面 F0008 和止挡面 F0016 互成斜角，面法向及有效范围见 faces.csv。先在 A 取三个非共线点，再以 F0008 的两个相距尽量远的点控制转角和法向平移。最后用 F0016 的止挡点消除沿 F0008 的残余滑移，按 STEP 原角度处置，不能将后两面强制拟合为相互垂直。避开过渡区。用稳定夹持和重复测量验证配准能力。图中 X、Y 始终指 STEP 直角坐标。

在 4 个 Ø3.20 孔的完整壁面 Z = 1.75 处拟合圆心。四中心平均作为组中心，差值对照图上 X、Y 限值。逐个比较 R7、起始角和相邻分度。首孔在第一象限，模型极角为 58.70°。第 2 页局部视图的横轴已旋转 13.70°，故看起来为 45°。沉孔深度相对 Z = 6.00 的真实平面量，不取已被修圆的孔唇。M3 仅为公开装配建议，不能保证任意头型均可通过 Ø5.20 的入口。核实头部直径、高度与工具空间。首件不用手指试行程。

Register the two inclined stops at their nominal angle. Clock the first bore at 58.70° in the STEP frame. Check driver access, finger clearance and pinch zones with an inert test block.
## 数字装配干涉记录

以下为理想刚体的正体积相交。可能来自舵机简化、打印件卡扣、装配姿态、特征差异或实际设计冲突。逐项检查，不能自行解释为已批准的过盈配合。F 表示从臂，L 表示主臂。00 为交付姿态，其他为抽样。坐标、间隙和角度详见同包模型的 qa/poses.csv、qa/baseline_contacts.csv。

|姿态|对象 1|对象 2|模型重叠 mm³|
|---|---|---|---|
|L00|motor6|trigger|1.297810|
|L01|motor6|trigger|1.287259|
|L02|motor6|trigger|1.297816|
|L03|motor6|trigger|1.297740|

## 检查顺序

1. 核对实物零件版本，记录打印方向、批次、材料和环境。先用舵机规或匹配件试配。安装面以平板和指示表查翘曲，清除残留支撑。
2. 完整圆孔段用塞规或影像仪。局部圆弧用对应弧段拟合，保留异形开口的斜面，不能擅自按包络圆钻通。螺纹、螺钉头、输出盘深度与线束空间需实测。装配孔按间隙定位试验，夹紧靠紧固件，未指定过渡或过盈配合。
3. 曲面使用同版 STEP 联合定义。先对齐功能面，再用不共线的功能点约束平移和转动，记录装夹及拟合区。对非功能自由曲面按法向偏差抽检，孔槽等尺寸特注优先。未能建立可重复基准时，仅记录比较值，停止合格判定。
4. 断电逐级试配，不得强行拉紧。手动检查两端位置、穿线和工具空间。F-J5 与 F-J6 换爪均待实测，禁止输出转接件。

Model interferences are listed above where available. Check the as-built hardware, cable routing and clearance. Fit trials and digital geometry do not constitute production approval.

## 关联数据

- features.csv 中 C 编号标识解析圆柱面组。p 为原点到轴线的垂足，vector 为正方向。轴向范围为 start 至 end，单位 mm。sweep 以度表示裁切包角的分段和。标成 ARC 的孔口需要保留实际非圆轮廓。
- faces.csv 按模型面列坐标范围、法向、锥角或圆环参数。edges.csv 按边列端点、弧长、半径和轴。曲面裁剪和相交以 STEP 为准。编号局限于该版提取，不能按 CAD 软件内部拓扑序号盲配。
- inspection.json 记录实际比例、尺寸和剖面，dwg.json 记录两个读取器的校验，freecad.json 记录重开结果。FCStd 内的原图页是矢量快照，另附实体联动校核页。FreeCAD 部分复杂轮廓在投影识面时会出现 OCC FaceFinder 警告，校核页仅作投影参考，检验采用实际 STEP 和原图。AutoCAD 2018 为目标格式，尚无 AutoCAD 实机验证。DWG/DXF 按纸面毫米横排各页，图间距 20 mm，量值由 DIMLFAC 换算。加工轮廓从实尺寸 STEP 提取。
