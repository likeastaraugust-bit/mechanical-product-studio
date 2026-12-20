# SO101-006　底座舵机支座 / Base servo holder

R1　｜　公开资料复原　｜　设计评审与试验用　｜　未做实物验证

**F00 与 mount 模型重叠 141.242 mm³。** Model overlap. Verify actual fit before use.

关联件为 005 / J1。同目录的 SO101-006.step 是配套几何，SHA-256 为 `f13462eea875727ae7cec7d190c59642444b9076c76cf2423bbe3c5b6c469587`。本文件、工程图、零件坐标和 STEP 应整套使用。若几何偏离或缺少文件，暂停试制并对照清单。

## 来源与差异

采用公开单件 STEP。装配位置按本项目校准 URDF，打印件材料暂选 PLA+，FDM 成形后冷却去支撑再做首件检验。图上尺寸来自模型，形位、工艺和检验要求为项目建议。不得把一般公差作为实际打印能力的证明。

公开 v4 总装第 5 项为 Base_08p v18:1。其体积 23717.1927 mm³，项目单件 23717.1927 mm³，差 +0.0000 mm³。按图中的独立 STEP 重建，使用 URDF 位姿。基座件，同基准检查。该差值来自 source_differences.csv 的同口径 CadQuery Volume(1e-6) 积分。FreeCAD 的默认积分容差有所不同，不能混用两套体积相减。仅比较体积不能证明两件可互换。

## 数字装配干涉记录

以下为理想刚体的正体积相交。可能来自舵机简化、打印件卡扣、装配姿态、特征差异或实际设计冲突。逐项检查，不能自行解释为已批准的过盈配合。F 表示从臂，L 表示主臂。00 为交付姿态，其他为抽样。坐标、间隙和角度详见同包模型的 qa/poses.csv、qa/baseline_contacts.csv。

|姿态|对象 1|对象 2|模型重叠 mm³|
|---|---|---|---|
|F00|base_motor|base|1.655427|
|F00|base_motor|motor1|6.190095|
|F00|base_motor|mount|141.242320|
|F00|base_motor|board|5.567743|
|F01|base_motor|base|1.655427|
|F01|base_motor|motor1|6.190095|
|F01|base_motor|mount|141.242320|
|F01|base_motor|board|5.567743|
|F02|base_motor|base|1.655427|
|F02|base_motor|motor1|6.190095|
|F02|base_motor|mount|141.242320|
|F02|base_motor|board|5.567743|
|F03|base_motor|base|1.655427|
|F03|base_motor|motor1|6.190095|
|F03|base_motor|mount|141.242320|
|F03|base_motor|board|5.567743|
|F04|base_motor|base|1.655427|
|F04|base_motor|motor1|6.190095|
|F04|base_motor|mount|141.242320|
|F04|base_motor|board|5.567743|
|F05|base_motor|base|1.655427|
|F05|base_motor|motor1|6.190095|
|F05|base_motor|mount|141.242320|
|F05|base_motor|board|5.567743|
|F06|base_motor|base|1.655427|
|F06|base_motor|motor1|6.190095|
|F06|base_motor|mount|141.242320|
|F06|base_motor|board|5.567743|
|F07|base_motor|base|1.655427|
|F07|base_motor|motor1|6.190095|
|F07|base_motor|mount|141.242320|
|F07|base_motor|board|5.567743|
|F08|base_motor|base|1.655427|
|F08|base_motor|motor1|6.190095|
|F08|base_motor|mount|141.242320|
|F08|base_motor|board|5.567743|
|F09|base_motor|base|1.655427|
|F09|base_motor|motor1|6.190095|
|F09|base_motor|mount|141.242320|
|F09|base_motor|board|5.567743|
|F10|base_motor|base|1.655427|
|F10|base_motor|motor1|6.190095|
|F10|base_motor|mount|141.242320|
|F10|base_motor|board|5.567743|
|F11|base_motor|base|1.655427|
|F11|base_motor|motor1|6.190095|
|F11|base_motor|mount|141.242320|
|F11|base_motor|board|5.567743|
|F12|base_motor|base|1.655427|
|F12|base_motor|motor1|6.190095|
|F12|base_motor|mount|141.242320|
|F12|base_motor|board|5.567743|
|F13|base_motor|base|1.655427|
|F13|base_motor|motor1|6.190095|
|F13|base_motor|mount|141.242320|
|F13|base_motor|board|5.567743|
|F14|base_motor|base|1.655427|
|F14|base_motor|motor1|6.190095|
|F14|base_motor|mount|141.242320|
|F14|base_motor|board|5.567743|
|F15|base_motor|base|1.655427|
|F15|base_motor|motor1|6.190095|
|F15|base_motor|mount|141.242320|
|F15|base_motor|board|5.567743|
|F16|base_motor|base|1.655427|
|F16|base_motor|motor1|6.190095|
|F16|base_motor|mount|141.242320|
|F16|base_motor|board|5.567743|
|F17|base_motor|base|1.655427|
|F17|base_motor|motor1|6.190095|
|F17|base_motor|mount|141.242320|
|F17|base_motor|board|5.567743|
|F18|base_motor|base|1.655427|
|F18|base_motor|motor1|6.190095|
|F18|base_motor|mount|141.242320|
|F18|base_motor|board|5.567743|
|F19|base_motor|base|1.655427|
|F19|base_motor|motor1|6.190095|
|F19|base_motor|mount|141.242320|
|F19|base_motor|board|5.567743|
|F20|base_motor|base|1.655427|
|F20|base_motor|motor1|6.190095|
|F20|base_motor|mount|141.242320|
|F20|base_motor|board|5.567743|
|F21|base_motor|base|1.655427|
|F21|base_motor|motor1|6.190095|
|F21|base_motor|mount|141.242320|
|F21|base_motor|board|5.567743|
|F22|base_motor|base|1.655427|
|F22|base_motor|motor1|6.190095|
|F22|base_motor|mount|141.242320|
|F22|base_motor|board|5.567743|
|F23|base_motor|base|1.655427|
|F23|base_motor|motor1|6.190095|
|F23|base_motor|mount|141.242320|
|F23|base_motor|board|5.567743|
|F24|base_motor|base|1.655427|
|F24|base_motor|motor1|6.190095|
|F24|base_motor|mount|141.242320|
|F24|base_motor|board|5.567743|
|F25|base_motor|base|1.655427|
|F25|base_motor|motor1|6.190095|
|F25|base_motor|mount|141.242320|
|F25|base_motor|board|5.567743|
|F26|base_motor|base|1.655427|
|F26|base_motor|motor1|6.190095|
|F26|base_motor|mount|141.242320|
|F26|base_motor|board|5.567743|
|F27|base_motor|base|1.655427|
|F27|base_motor|motor1|6.190095|
|F27|base_motor|mount|141.242320|
|F27|base_motor|board|5.567743|
|L00|base_motor|base|1.655427|
|L00|base_motor|motor1|6.190095|
|L00|base_motor|mount|141.242320|
|L00|base_motor|board|5.567743|
|L01|base_motor|base|1.655427|
|L01|base_motor|motor1|6.190095|
|L01|base_motor|mount|141.242320|
|L01|base_motor|board|5.567743|
|L02|base_motor|base|1.655427|
|L02|base_motor|motor1|6.190095|
|L02|base_motor|mount|141.242320|
|L02|base_motor|board|5.567743|
|L03|base_motor|base|1.655427|
|L03|base_motor|motor1|6.190095|
|L03|base_motor|mount|141.242320|
|L03|base_motor|board|5.567743|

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
