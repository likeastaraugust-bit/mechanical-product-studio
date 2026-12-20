# SO101-008　Seeed 备选安装板 / Seeed mount

R1　｜　公开资料复原　｜　设计评审与试验用　｜　未做实物验证

**007 / 008 互斥。尚无 Seeed 板卡实装验证。** Alternative only. PCB and connector fit unverified.

关联件为 005 / PCB。同目录的 SO101-008.step 是配套几何，SHA-256 为 `7410dc0e5f53c89c14f0679f10c566e66ba06f6d9993f9ea65055874d0914a26`。本文件、工程图、零件坐标和 STEP 应整套使用。若几何偏离或缺少文件，暂停试制并对照清单。

## 来源与差异

采用公开单件 STEP。装配位置按本项目校准 URDF，打印件材料暂选 PLA+，FDM 成形后冷却去支撑再做首件检验。图上尺寸来自模型，形位、工艺和检验要求为项目建议。不得把一般公差作为实际打印能力的证明。

本件没有采用从臂 v4 总装的同名实例校核，两种安装板和主从专用末端不能混装。


## 卡扣与沉孔入口

图上 Z = 4 为板面名义高度。沉孔深度从该侧实际板面测量。试装不能只看沉孔的名义直径。内列 C004、C006 轴线 Y = ±10.50。卡扣顶边 |Y| = 9.0588265。取直径 3.60 的同轴圆柱自 Z = 4 到 9，名义单侧遮挡 9.0588265 − (10.50 − 1.80) = 0.3588265 mm。与每处卡扣重叠约 0.637701 mm³。外列 C010 和 C012 的同一探针未检出体积重叠。详见第 3 页和 inspection.json 的 access_probe。

该圆柱是工具空间的试探包络。不代表已选定的刀具、螺钉头或紧固路径。先核实实际头型、螺丝刀、间隔件和放入路径，必要时重新设计或调整工艺。禁止强行从上方穿过卡扣或直接削薄。未核实 Seeed 板卡和供电接头的实物版本。

An axial Ø3.60 probe intersects the two inner clip lips. Check fastener and tool access before a trial. No hardware or material removal is authorised by this check.

## 数字装配干涉记录

以下为理想刚体的正体积相交。可能来自舵机简化、打印件卡扣、装配姿态、特征差异或实际设计冲突。逐项检查，不能自行解释为已批准的过盈配合。F 表示从臂，L 表示主臂。00 为交付姿态，其他为抽样。坐标、间隙和角度详见同包模型的 qa/poses.csv、qa/baseline_contacts.csv。

现有抽样表未检出本键的正重叠记录。未参与同构型试装的零件也会没有记录，不能据此推断有充分余隙。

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
