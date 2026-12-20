# SO101-007　微雪安装板 / Waveshare mount

R1　｜　公开资料复原　｜　设计评审与试验用　｜　未做实物验证

**007 / 008 互斥。v4 板版本不同，存在重叠。** Different mount versions. Check PCB and ports.

关联件为 005 / PCB。同目录的 SO101-007.step 是配套几何，SHA-256 为 `16510f5aedf04186d34aa279207d0d354d4b08c1d179a46a9974b1430d0702f8`。本文件、工程图、零件坐标和 STEP 应整套使用。若几何偏离或缺少文件，暂停试制并对照清单。

## 来源与差异

采用公开单件 STEP。装配位置按本项目校准 URDF，打印件材料暂选 PLA+，FDM 成形后冷却去支撑再做首件检验。图上尺寸来自模型，形位、工艺和检验要求为项目建议。不得把一般公差作为实际打印能力的证明。

公开 v4 总装第 96 项为 WaveShare_Mounting_Plate_SO101 v4:1。其体积 9097.2255 mm³，项目单件 9093.3062 mm³，差 -3.9193 mm³。按所选板型定位，微雪使用独立 v2 装配基准。基座件，同基准检查。该差值来自 source_differences.csv 的同口径 CadQuery Volume(1e-6) 积分。FreeCAD 的默认积分容差有所不同，不能混用两套体积相减。仅比较体积不能证明两件可互换。


## 安装板方向和版本

板面 A 在 Z = 0，朝向控制板。正 Z 侧为卡扣，Z = 4 是其周围的板面。将从臂交付姿态的板卡转回 007 局部坐标，板卡基板约在 Z = −3.60 至 −2.00。名义间隔为 2.00 mm。要量实际间隔件、板卡和连接器，不能假定直接接触。v4 总装与交付版的安装板位置差为 0.990909 mm。控制板即使可就位，卡扣与 006 的模型重叠仍需复查。

The PCB faces datum A with a nominal 2.00 mm gap in the project assembly. The clip is on the opposite side. Check the controller version and measure the spacers before assembly.

## 数字装配干涉记录

以下为理想刚体的正体积相交。可能来自舵机简化、打印件卡扣、装配姿态、特征差异或实际设计冲突。逐项检查，不能自行解释为已批准的过盈配合。F 表示从臂，L 表示主臂。00 为交付姿态，其他为抽样。坐标、间隙和角度详见同包模型的 qa/poses.csv、qa/baseline_contacts.csv。

|姿态|对象 1|对象 2|模型重叠 mm³|
|---|---|---|---|
|F00|base_motor|mount|141.242320|
|F00|mount|board|27.951651|
|F01|base_motor|mount|141.242320|
|F01|mount|board|27.951651|
|F02|base_motor|mount|141.242320|
|F02|mount|board|27.951651|
|F03|base_motor|mount|141.242320|
|F03|mount|board|27.951651|
|F04|base_motor|mount|141.242320|
|F04|mount|board|27.951651|
|F05|base_motor|mount|141.242320|
|F05|mount|board|27.951651|
|F06|base_motor|mount|141.242320|
|F06|mount|board|27.951651|
|F07|base_motor|mount|141.242320|
|F07|mount|board|27.951651|
|F08|base_motor|mount|141.242320|
|F08|mount|board|27.951651|
|F09|base_motor|mount|141.242320|
|F09|mount|board|27.951651|
|F10|base_motor|mount|141.242320|
|F10|mount|board|27.951651|
|F11|base_motor|mount|141.242320|
|F11|mount|board|27.951651|
|F12|base_motor|mount|141.242320|
|F12|mount|board|27.951651|
|F13|base_motor|mount|141.242320|
|F13|mount|board|27.951651|
|F14|base_motor|mount|141.242320|
|F14|mount|board|27.951651|
|F15|base_motor|mount|141.242320|
|F15|mount|board|27.951651|
|F16|base_motor|mount|141.242320|
|F16|mount|board|27.951651|
|F17|base_motor|mount|141.242320|
|F17|mount|board|27.951651|
|F18|base_motor|mount|141.242320|
|F18|mount|board|27.951651|
|F19|base_motor|mount|141.242320|
|F19|mount|board|27.951651|
|F20|base_motor|mount|141.242320|
|F20|mount|board|27.951651|
|F21|base_motor|mount|141.242320|
|F21|mount|board|27.951651|
|F22|base_motor|mount|141.242320|
|F22|mount|board|27.951651|
|F23|base_motor|mount|141.242320|
|F23|mount|board|27.951651|
|F24|base_motor|mount|141.242320|
|F24|mount|board|27.951651|
|F25|base_motor|mount|141.242320|
|F25|mount|board|27.951651|
|F26|base_motor|mount|141.242320|
|F26|mount|board|27.951651|
|F27|base_motor|mount|141.242320|
|F27|mount|board|27.951651|
|L00|base_motor|mount|141.242320|
|L00|mount|board|27.951651|
|L01|base_motor|mount|141.242320|
|L01|mount|board|27.951651|
|L02|base_motor|mount|141.242320|
|L02|mount|board|27.951651|
|L03|base_motor|mount|141.242320|
|L03|mount|board|27.951651|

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
