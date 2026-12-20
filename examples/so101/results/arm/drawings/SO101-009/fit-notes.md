# SO101-009　肩部回转架 / Shoulder carrier

R1　｜　公开资料复原　｜　设计评审与试验用　｜　未做实物验证

**F00 与 motor1 模型重叠 1.649 mm³。** Model overlap. Verify actual fit before use.

关联件为 010 / 011 / J1 / J2。同目录的 SO101-009.step 是配套几何，SHA-256 为 `a392681efb05bf4009c17115a9b3e37bbee9d2fcfe25e2066b11b95aaa380915`。本文件、工程图、零件坐标和 STEP 应整套使用。若几何偏离或缺少文件，暂停试制并对照清单。

## 来源与差异

采用公开单件 STEP。装配位置按本项目校准 URDF，打印件材料暂选 PLA+，FDM 成形后冷却去支撑再做首件检验。图上尺寸来自模型，形位、工艺和检验要求为项目建议。不得把一般公差作为实际打印能力的证明。

公开 v4 总装第 2 项为 Rotation_Pitch_SO101 v8:1。其体积 68811.4959 mm³，项目单件 68811.4959 mm³，差 +0.0000 mm³。按图中的独立 STEP 重建，使用 URDF 位姿。活动链，两种姿态仅比较局部几何。该差值来自 source_differences.csv 的同口径 CadQuery Volume(1e-6) 积分。FreeCAD 的默认积分容差有所不同，不能混用两套体积相减。仅比较体积不能证明两件可互换。

## 项目试验配准方法与孔组测量

第一面 A 取 Y = 46.40 的耳内平面，第二面 X = −59.80 背面，第三面 Z = −23.00 小耳外面。孔组中心在 X = −12.00、Z = 0，由 +X 向 −Z 量角。两耳共用坐标。当前两臂模型 J1 舵盘孔组与回转架偏心约 0.202 mm，大于名义 R1.60 弧对 Ø3.00 圆杆的 0.10 mm 单边余量。实际螺钉、开口和装配基准需核实，不能用拧紧消除偏心。

按先后次序约束 3、2、1 个自由度。三处平面在 faces.csv 内按方向和坐标筛选。首面采非共线点，第二面取相距尽量远的点，第三面锁定剩余平移。先拟合首面，再保持正交关系依序约束后两面。测点避开孔口、圆角、筋、翘边和支撑痕，不允许使用被检孔组参与配准。所有基准用同一 STEP 局部坐标。

各小孔取完整轴段中部的截面，排除斜边后对有效弧段最小二乘拟圆。每侧四孔中心的算术平均值为该孔组实测中心。比较组中心偏移、各半径和角度，按同一坐标投影核对两侧。登记点集、拟合残差与重复性，无法保持刚体定位时终止判定。

Trial registration uses three ordered planes. Exclude inspected holes. Fit arc centres at mid-web, then compare the four-centre mean and angular spacing in the common STEP frame.

## 数字装配干涉记录

以下为理想刚体的正体积相交。可能来自舵机简化、打印件卡扣、装配姿态、特征差异或实际设计冲突。逐项检查，不能自行解释为已批准的过盈配合。F 表示从臂，L 表示主臂。00 为交付姿态，其他为抽样。坐标、间隙和角度详见同包模型的 qa/poses.csv、qa/baseline_contacts.csv。

|姿态|对象 1|对象 2|模型重叠 mm³|
|---|---|---|---|
|F00|motor1|shoulder|1.648877|
|F00|motor2|shoulder|0.036440|
|F00|shoulder_motor|shoulder|0.112215|
|F01|motor1|shoulder|1.648877|
|F01|motor2|shoulder|0.036440|
|F01|shoulder_motor|shoulder|0.112215|
|F02|motor1|shoulder|1.648877|
|F02|motor2|shoulder|0.036440|
|F02|shoulder_motor|shoulder|0.112215|
|F03|motor1|shoulder|1.648877|
|F03|motor2|shoulder|0.036440|
|F03|shoulder_motor|shoulder|0.112215|
|F04|motor1|shoulder|1.648877|
|F04|motor2|shoulder|0.036440|
|F04|shoulder_motor|shoulder|0.112215|
|F05|motor1|shoulder|1.648877|
|F05|motor2|shoulder|0.036440|
|F05|shoulder_motor|shoulder|0.112215|
|F06|motor1|shoulder|1.648877|
|F06|motor2|shoulder|0.036440|
|F06|shoulder_motor|shoulder|0.112215|
|F07|motor1|shoulder|1.648877|
|F07|motor2|shoulder|0.036440|
|F07|shoulder_motor|shoulder|0.112215|
|F08|motor1|shoulder|1.648877|
|F08|motor2|shoulder|0.036440|
|F08|shoulder_motor|shoulder|0.112215|
|F09|motor1|shoulder|1.648877|
|F09|motor2|shoulder|0.036440|
|F09|shoulder_motor|shoulder|0.112215|
|F10|motor1|shoulder|1.648877|
|F10|motor2|shoulder|0.036440|
|F10|shoulder_motor|shoulder|0.112215|
|F11|motor1|shoulder|1.648877|
|F11|motor2|shoulder|0.036440|
|F11|shoulder_motor|shoulder|0.112215|
|F12|motor1|shoulder|1.648877|
|F12|motor2|shoulder|0.036440|
|F12|shoulder_motor|shoulder|0.112215|
|F13|motor1|shoulder|1.648877|
|F13|motor2|shoulder|0.036440|
|F13|shoulder_motor|shoulder|0.112215|
|F14|motor1|shoulder|1.648877|
|F14|motor2|shoulder|0.036440|
|F14|shoulder_motor|shoulder|0.112215|
|F15|motor1|shoulder|1.648877|
|F15|motor2|shoulder|0.036440|
|F15|shoulder_motor|shoulder|0.112215|
|F16|motor1|shoulder|1.648877|
|F16|motor2|shoulder|0.036440|
|F16|shoulder_motor|shoulder|0.112215|
|F17|motor1|shoulder|1.648877|
|F17|motor2|shoulder|0.036440|
|F17|shoulder_motor|shoulder|0.112215|
|F18|motor1|shoulder|1.648877|
|F18|motor2|shoulder|0.036440|
|F18|shoulder_motor|shoulder|0.112215|
|F19|motor1|shoulder|1.648877|
|F19|motor2|shoulder|0.036440|
|F19|shoulder_motor|shoulder|0.112215|
|F20|motor1|shoulder|1.648877|
|F20|motor2|shoulder|0.036440|
|F20|shoulder_motor|shoulder|0.112215|
|F21|motor1|shoulder|1.648877|
|F21|motor2|shoulder|0.036440|
|F21|shoulder_motor|shoulder|0.112215|
|F22|motor1|shoulder|1.648877|
|F22|motor2|shoulder|0.036440|
|F22|shoulder_motor|shoulder|0.112215|
|F23|motor1|shoulder|1.648877|
|F23|motor2|shoulder|0.036440|
|F23|shoulder_motor|shoulder|0.112215|
|F24|motor1|shoulder|1.648877|
|F24|motor2|shoulder|0.036440|
|F24|shoulder_motor|shoulder|0.112215|
|F25|motor1|shoulder|1.648877|
|F25|motor2|shoulder|0.036440|
|F25|shoulder_motor|shoulder|0.112215|
|F26|motor1|shoulder|1.648877|
|F26|motor2|shoulder|0.036440|
|F26|shoulder_motor|shoulder|0.112215|
|F27|motor1|shoulder|1.648877|
|F27|motor2|shoulder|0.036440|
|F27|shoulder_motor|shoulder|0.112215|
|L00|motor1|shoulder|1.648877|
|L00|motor2|shoulder|0.036440|
|L00|shoulder_motor|shoulder|0.112215|
|L01|motor1|shoulder|1.648877|
|L01|motor2|shoulder|0.036440|
|L01|shoulder_motor|shoulder|0.112215|
|L02|motor1|shoulder|1.648877|
|L02|motor2|shoulder|0.036440|
|L02|shoulder_motor|shoulder|0.112215|
|L03|motor1|shoulder|1.648877|
|L03|motor2|shoulder|0.036440|
|L03|shoulder_motor|shoulder|0.112215|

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
