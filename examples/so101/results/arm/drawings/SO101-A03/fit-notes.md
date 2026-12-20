# SO101-A03　主臂手柄机构 / Leader end assembly

R1　｜　公开资料复原　｜　设计评审与试验用　｜　无实物验证

**存在模型重叠，试装前须逐项复核。** 初次试验保持空载。不得以图示分解位移、校核姿态或离散抽样作为运动指令。未验证扭矩、强度、寿命、负载或连续全行程。未完成首件实测，禁止生产放行。

For design review and test. Existing model interferences remain. No physical build, rated load, torque, durability or continuous motion has been validated.

## 配套与坐标  /  Identity and frame

- 配套文件为 `SO101-A03.step`，SHA-256 为 `e7aa8d992a7159823f8c0f2514ddf28c7e669c222b18682aba056da16cd150a0`。
- 母本为 `release/leader.step`，SHA-256 为 `1766d2ce2ff6572ee15934dc09c1074c31927b22dc83ff6158098ebcffbefd3d`，抽取具名实例，保持原装配姿态和世界坐标。本图对应 4 个一级实例、4 个实体。按 `release/bom.csv` 中 leader 构型的行次编号，从 1 起计。A04 增补 23 号 plate_A。bom.csv 与图面气球使用同一份数据。
- 第一角法。主视从 −Y 看向工件，+X 侧的右视图在左，+Z 俯视图在下。每个局部视图 U 向右、V 向上、W 指向读者。基座支承面为 Z = 0，原点为 J1 轴在该面上的投影。参考外廓仅对当前校核姿态有效，不含线束、夹具和运动扫掠。
- assembly.json 保存装配位姿矩阵与分解位移。右手毫米系作用于列向量，世界点为 `pose × [x,y,z,1]`，分解时仅将前三个分量加上 `offset`，复位时去掉该位移。引线指向该实例的可见边。分解图保留姿态，虚线连接配对位置。位移仅为展示而设，不能据此推定实际拆装方向、顺序或碰撞安全。
- 图中括号内数值为核对尺寸。未注材料和公差按各单件图。打印件 PLA+ / FDM 与试装板 6061-T6 / CNC 均为项目试选。先去支撑毛刺、检查翘曲和孔口，照单件基准量座面、孔轴与包络，确认配件版本后试合。严禁自行补孔扩孔或强拉对正。

## 资料用量与换件边界  /  Hardware and limits

fasteners.csv 独立列示资料推算，STEP 中螺钉实体数为 0，线束、桌夹和工具亦不计入 BOM。本图覆盖工序估计 M2×6 共 5 颗，M3×6 中心 1 颗、外圈 8 颗，外挂候选 M3×8 为 0 颗。J5 外圈归入末端分装，J5 中心归入整机前段。整机已包含分装相同位置，不得相加。板卡紧固件、隔柱、相机与备件另核。M2 为装配资料的名称，可能对应自攻形式。上游 V4 的 #11 至 #34 为英制自攻占位，#35 至 #78 为 44 枚 M3×6 外圈，另示 J5 中心 #95，不代表本项目完整用量。以实件核对头形、牙型、有效长度、工具和允许扭矩。

STS3215_03a 为替代单实体简模。公开整机 #84 至 #89 含无效体，项目以独立简模替换并按孔组定相，仅 J5 去掉背环。壳体和盘在 STEP 中合为一个模型。打印件 Ø3.2 与舵盘简模 Ø2.5、名义节圆 Ø14 只用于 J5 和 J6 的图纸核对，部分座孔为开口弧。F-J5 解除整个从臂末端，连 J6 与固定指一起取下。F-J6 仅解除活动爪，保留 J6 与固定指。须核实凸台、止口、孔位相位、端面、旋向、螺纹、孔深和运动干涉。两个换爪接口均待实测，禁止生成转接件。

Hardware counts are document estimates. STEP contains no screw solids. Confirm all supplied fasteners, machining conditions and actual disc geometry before trial. Both tool-change interfaces remain on hold.


## J5 外圈停检  /  J5 outer pattern on hold

**位置 16 的 C035 与 C037 直送受阻。** 014 上壁和导轨位于负 X 路径中。即使手柄和 J6 均未装，狭窄处仍与 Ø1.2 试棒相交。 先停在预装前，核实侧送或其他实际进退路径、螺钉头和刀杆空间、转动与退出余量。路径未证实，禁止强送、削壁、扩孔或据此指定工具。对侧 C042、C044 未见正体积重叠，Ø6 与名义孔径相等，零重叠不保证间隙。

仅取 SO101-014 单件，用单件局部坐标。各试棒从扩口台阶向 +Z 让开 0.001 mm，范围 Z 3.001000 至 73.001000。+Z 为检验圆柱延伸方向，未定义装入或拆出轨迹。两列坐标及区间为 mm，三列体积为 mm³。见 SO101-A03 第 05 页，左表列出三维相交量，剖面只反映切中部分。

|扩口|X|Y|Ø6|Ø2|Ø1.2|Ø6 局部 Z 区间|
|---|---:|---:|---:|---:|---:|---|
|C035|-4.94975|-4.94975|43.433824|1.123292|0.073680|35.750000..41.850000|
|C037|-4.94975|+4.94975|43.433824|1.123309|0.073680|35.750000..41.850000|
|C042|+4.94975|-4.94975|0.000000|0.000000|0.000000|—|
|C044|+4.94975|+4.94975|0.000000|0.000000|0.000000|—|

j5-access.csv 记录 12 次只读实体布尔试验、各连通区段的包络及默认积分体积。另用积分容差 1e−7 复核，最大体积差 0.000009 mm³。试棒只作遮挡筛查，不进 STEP、不列采购。

Both −X positions are blocked even with J6 removed. Stop before assembly. Side entry, actual driver clearance and withdrawal remain unverified. The +X positions show no positive-volume overlap on the isolated print. No working clearance or physical tool is approved.



## 主臂末端  /  Leader end

配套分装为 SO101-A03，整机为 SO101-A01。气球 16 对应 014 腕件，17 对应 015 手柄，18 对应 016 扳机。16 与 17 同属 gripper_link，均随 J5 滚转。15 为 J6 舵机，只有 18 接其输出盘转动。主臂专用件依据独立 STEP 和主臂 URDF，原始从臂总装没有这一组。

**装回建议**　支撑腕部，先按 A03 第 05 页停检。J6 与手柄均未装时仍有两处直送受阻。侧送、刀杆及退出空间核实后才可接合 16 和 J5。试合 17 与 16，再装 15，接 J5 至 J6 的线，避开扳机。固定 18 时只用输出面四个外圈位置，保持扳机环与握把分离。LeRobot 把手柄置于 J6 之前，Robonine 先合腕件与手柄，微雪照片把手柄放在扳机之后。优先按实际套件、工具遮挡和记录的工序复原。主臂 J6 简模保留背盘，LeRobot 与 Robonine 仅说明驱动盘，微雪另述背盘，实装须核对。

**停检位置**　先量 16 的 Z 37.95、41.85 候选面与 17 的 Z 38、41.75 候选面。不可强压或用螺钉拉正。沿手柄局部 (+0.95106, 0, −0.30902) 依次为 Ø4 通道、Ø2.2 孔与腕件 Ø1.2 底孔。核对头径、刀杆、同轴度、底孔成形与有效牙长。肩面到孔底约 10 mm，仅表示模型轴向距离。检查扳机两端、握把间隙、手指夹点与线束余量。

04 页剖面采用 014 和 015 的共同局部系，在 Y = 0 处切取。D 按轴线旋转 +18°，E 放大 X = −12 附近的重合区。E 的 0.10 是两件实体叠入量，不能当作预定过盈。该切面出现 1.621 mm² 公共区域。L00 原始校核记录的三维重叠为 29.387 mm³，本套 STEP 重开后重新求交为 29.385 mm³，保留两种数值供核查。两次计算都判为有干涉。

**拆回建议**　卸载、支撑、停控并断开驱动供电和数据。记录盘位和线夹方向后，先解除扳机四个外圈位置，释放 J5 至 J6 线缆，处理中心、盘和四颗机身件。自手柄斜孔退出紧固件并移去手柄，最后按核实过的工具路径解除腕件。即使已移走 J6 和手柄也不得强行直送。若实物为另一工序，按实装记录检查遮挡和支撑后逆序处理。

The handle stays with the wrist. The trigger alone follows J6. Check the supplied rear disc and the angled pilot. The handle and wrist solids overlap. Stop before forcing either the fit or the screw. Support and isolate before removal, record phases and inspect trigger clearance and cable routing.

## 抽样与干涉  /  Sampled contacts

L00 为当前校核姿态，另有 3 个离散姿态。poses.csv 的计数为一期整臂记录。contacts.csv 保留所属构型与本图构件相关的原始近邻和穿插数据。overlap 为 True 表示超过 0.000001 mm³ 的模型公共体积。included 表示双方均在本图范围内，upstream 表示另一方在母装配。以下为 L00 正体积对，其中本图内部 3 对。数值细差可能来自曲面积分及 STEP 转换，均应核对实件。校核不能替代连续运动检查。

|构件 A|构件 B|模型重叠 mm³|范围|
|---|---|---:|---|
|grip|handle|29.387004|included|
|motor6|grip|10.248981|included|
|motor6|trigger|1.297810|included|
|motor5|grip|0.000492|upstream|

## 数据与查证  /  Traceability

1. 固定来源为 [TheRobotStudio SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100/tree/141aea7bcac2744d92998e30268c413202a56f96)。依据独立单件 STEP、校准版 URDF 与项目一期重建，校核姿态有别于上游 V4 原始姿态。
2. 工序及紧固件称谓参照 [LeRobot SO-101 固定文档](https://github.com/huggingface/lerobot/blob/7b8becc3678ce997f3ed942d2f46db538642b266/docs/source/so101.mdx#L231-L355)。对照 [Robonine](https://robonine.com/docs/so-arm101/)、[微雪套件](https://www.waveshare.net/wiki/SO-ARM100/101_%E5%A5%97%E4%BB%B6%E7%BB%84%E8%A3%85) 及 [原相机架螺母安装说明](https://github.com/TheRobotStudio/SO-ARM100/blob/141aea7bcac2744d92998e30268c413202a56f96/Optional/SO101_Wrist_Cam_Hex-Nut_Mount_32x32_UVC_Module/README.md#L20-L51)。资料差异须按所收套件复查。
3. inspection.json 记录 STEP 校核、视向、尺寸、局部切面和排版。dwg.json 与 freecad.json 分别记录 DWG 往返及 FreeCAD 重开。DWG/DXF 采用 A2 纸面毫米，各页横排、间隔 20 mm，原生尺寸经 DIMLFAC 换算。FCStd 保留矢量原图，另有联动校核页，复杂面识别可能有内核警告。目标 DWG 为 AutoCAD 2018，未在 AutoCAD 实机验证。几何核查请用匹配 STEP，重建后重新核验清单。
