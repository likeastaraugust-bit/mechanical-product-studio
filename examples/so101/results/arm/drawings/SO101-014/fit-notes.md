# SO101-014　主臂腕件 / Leader wrist

R1　｜　公开资料复原　｜　设计评审与试验用　｜　未做实物验证

**L00 与 handle 模型重叠 29.387 mm³。** Model overlap. Verify actual fit before use.

关联件为 015 / 016 / J5 / J6。同目录的 SO101-014.step 是配套几何，SHA-256 为 `6456ef0daa2506c1ffe6a0b3848c79b521a4e0545fb7191e83e627a4acbc4fe5`。本文件、工程图、零件坐标和 STEP 应整套使用。若几何偏离或缺少文件，暂停试制并对照清单。

## 来源与差异

采用公开单件 STEP。装配位置按本项目校准 URDF，打印件材料暂选 PLA+，FDM 成形后冷却去支撑再做首件检验。图上尺寸来自模型，形位、工艺和检验要求为项目建议。不得把一般公差作为实际打印能力的证明。

本件没有采用从臂 v4 总装的同名实例校核，两种安装板和主从专用末端不能混装。


## J5 直入受阻，停检

负 X 的两处扩大段 C035 / C037 上方有实体遮挡。未装入 J6 时，沿孔轴由 Z = 3.001 到 73.001 的直圆柱仍与本体相交。Ø6 的交叠为各约 43.434 mm³，Ø2 各约 1.123 mm³。Ø1.2 试棒仍受阻。另两处正 X 位置未检出同类重叠。数值见 inspection.json 的 hub_access。

试棒只代表直线包络，不定义工具、头型或操作工艺。先核实侧向送入、实际工具角度和接合路径，未核实前停止。不得硬压、改孔或切削遮挡区。

Straight access to both negative-X J5 recesses is blocked even before fitting J6. Hold until side access and actual driver clearance are verified. No material removal is authorised.


## 主臂腕件配准

在 Z = 0 的舵盘贴合面 A 取三点，避开中心凸缘、孔口和斜面。随后取 X = −35.20 外端面的两个分离点和 Y = −24.00 面上一点。以同一局部坐标量各 J5 小孔 Z = 1.50 处圆弧中心。取四中心的平均作为组心。组心、分布半径和 45° 起始角分别检验。两排 J6 壳体孔检查侧向错位。X 向 Ø10 通道的名义长度为 20.20，中心 Y = +0.35，Z = +23.40。先核实实际用途和通路。

## 手柄插接与斜孔

014 与 015 的相对位置在本项目中取公开装配位置。断面 X = −14.00 处，轨顶为 Z = 41.85，槽顶为 41.75，约有 0.10 mm 名义侵入。两侧平面 37.95 与 38.00 的差为 0.05 mm，不能抵消轨顶干涉。轨根宽 9.466 mm，槽口宽 9.295 mm，差约 0.171 mm。轨顶宽 12.000 mm，槽顶宽 11.862 mm，差约 0.138 mm。两件高度与斜边不同，宽度差仅用于筛查。完整理想刚体在 L00 相交约 29.387 mm³。先查版本、打印变形和可用间隙，在实际量测前保持停检。严禁用紧固件拉合。

从螺钉头向内的方向 D = (0.9510565, 0, −0.3090170)。轴线最近点 P0 = (9.151287, 0, 28.164764)。线上位置为 P0 + tD。C-C 以 D 为横轴，N = (0.3090170, 0, 0.9510565) 为竖轴。015 台阶在 t = −38.2853，014 盲孔底在 t = −28.2853。二者轴向名义相差 10.00 mm。若仅以教程的头下长度 6 mm 做试算，钉端 t = −32.2853，与盲端还差 4 mm。斜口、头部、有效牙长和底孔实际成形方式均未核实，不得据此确定螺纹或旋合强度。斜孔轴线的位置公差在 P0 所在的法截面 t = 0 处比较，依据孔壁有效段拟合并外推。读取角度后记录拟合和外推不确定度。

No release for the interfering rail. The 1.20 pilot is model geometry. Verify actual thread formation, head fit, engagement and material before tightening.
## 数字装配干涉记录

以下为理想刚体的正体积相交。可能来自舵机简化、打印件卡扣、装配姿态、特征差异或实际设计冲突。逐项检查，不能自行解释为已批准的过盈配合。F 表示从臂，L 表示主臂。00 为交付姿态，其他为抽样。坐标、间隙和角度详见同包模型的 qa/poses.csv、qa/baseline_contacts.csv。

|姿态|对象 1|对象 2|模型重叠 mm³|
|---|---|---|---|
|L00|motor5|grip|0.000492|
|L00|motor6|grip|10.248981|
|L00|grip|handle|29.387004|
|L01|motor5|grip|0.000492|
|L01|motor6|grip|10.248981|
|L01|grip|handle|29.387004|
|L02|motor5|grip|0.000492|
|L02|motor6|grip|10.248981|
|L02|grip|handle|29.387004|
|L03|motor5|grip|0.000492|
|L03|motor6|grip|10.248981|
|L03|grip|handle|29.387004|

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
