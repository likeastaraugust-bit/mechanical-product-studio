# SO101-A01　主臂总装 / Leader assembly

R1　｜　公开资料复原　｜　设计评审与试验用　｜　无实物验证

**存在模型重叠，试装前须逐项复核。** 初次试验保持空载。不得以图示分解位移、校核姿态或离散抽样作为运动指令。未验证扭矩、强度、寿命、负载或连续全行程。未完成首件实测，禁止生产放行。

For design review and test. Existing model interferences remain. No physical build, rated load, torque, durability or continuous motion has been validated.

## 配套与坐标  /  Identity and frame

- 配套文件为 `SO101-A01.step`，SHA-256 为 `1766d2ce2ff6572ee15934dc09c1074c31927b22dc83ff6158098ebcffbefd3d`。
- 母本为 `release/leader.step`，SHA-256 为 `1766d2ce2ff6572ee15934dc09c1074c31927b22dc83ff6158098ebcffbefd3d`，直接使用一期整机文件，未重写字节。本图对应 21 个一级实例、149 个实体。按 `release/bom.csv` 中 leader 构型的行次编号，从 1 起计。A04 增补 23 号 plate_A。bom.csv 与图面气球使用同一份数据。
- 第一角法。主视从 −Y 看向工件，+X 侧的右视图在左，+Z 俯视图在下。每个局部视图 U 向右、V 向上、W 指向读者。基座支承面为 Z = 0，原点为 J1 轴在该面上的投影。参考外廓仅对当前校核姿态有效，不含线束、夹具和运动扫掠。
- assembly.json 保存装配位姿矩阵与分解位移。右手毫米系作用于列向量，世界点为 `pose × [x,y,z,1]`，分解时仅将前三个分量加上 `offset`，复位时去掉该位移。引线指向该实例的可见边。分解图保留姿态，虚线连接配对位置。位移仅为展示而设，不能据此推定实际拆装方向、顺序或碰撞安全。
- 图中括号内数值为核对尺寸。未注材料和公差按各单件图。打印件 PLA+ / FDM 与试装板 6061-T6 / CNC 均为项目试选。先去支撑毛刺、检查翘曲和孔口，照单件基准量座面、孔轴与包络，确认配件版本后试合。严禁自行补孔扩孔或强拉对正。

## 资料用量与换件边界  /  Hardware and limits

fasteners.csv 独立列示资料推算，STEP 中单列结构螺钉实例数为 0，板卡内部造型不拆计，线束、桌夹和工具亦不计入 BOM。本图覆盖工序估计 M2×6 共 25 颗，M3×6 中心 6 颗、外圈 40 颗，外挂候选 M3×8 为 0 颗。J5 外圈归入末端分装，J5 中心归入整机前段。整机已包含分装相同位置，不得相加。板卡紧固件、隔柱、相机与备件另核。M2 为装配资料的名称，可能对应自攻形式。上游 V4 的 #11 至 #34 为英制自攻占位，#35 至 #78 为 44 枚 M3×6 外圈，另示 J5 中心 #95，不代表本项目完整用量。以实件核对头形、牙型、有效长度、工具和允许扭矩。

STS3215_03a 为替代单实体简模。公开整机 #84 至 #89 含无效体，项目以独立简模替换并按孔组定相，仅 J5 去掉背环。壳体和盘在 STEP 中合为一个模型。打印件 Ø3.2 与舵盘简模 Ø2.5、名义节圆 Ø14 只用于 J5 和 J6 的图纸核对，部分座孔为开口弧。F-J5 解除整个从臂末端，连 J6 与固定指一起取下。F-J6 仅解除活动爪，保留 J6 与固定指。须核实凸台、止口、孔位相位、端面、旋向、螺纹、孔深和运动干涉。两个换爪接口均待实测，禁止生成转接件。

Hardware counts are document estimates. No structural screw is a separate STEP occurrence. Confirm all supplied fasteners, machining conditions and actual disc geometry before trial. Both tool-change interfaces remain on hold.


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


## 底座及板卡  /  Base and controls

**支承**　005 的参考包络为 87 × 110.925 × 72。底部承力面为多条筋。按实物复核桌厚、局部平整度、支承筋、夹持面、夹具行程、全臂稳定性与运动空间。每臂双夹，拆卸时保持支承至最后。禁止将板卡四孔当作桌面固定孔。

**朝向与版本**　位置 4 为微雪安装板 007 单件 v2。局部 Z = 0 面朝 PCB，Z = 4 为卡扣面，Z = 7.60 为扣顶。第 19 项为含 125 个实体的板卡总成，接口另列 20 与 21，分列为核对实例，不指示拆焊。PCB 基材 Z −3.60 至 −2.00，板件整体包络约 Z −14.60 至 +4.00。板与安装板以隔柱连接。04 页 A–A 沿安装板 Y = 14 剖切，按实部件截取基材、两隔柱、安装板及 006。未切入的电子元件在板侧正投影识别。基材、隔柱及板卡自带的头部造型均留在原总成内，不作为散装紧固件另计。

**干涉**　边界支座和安装板的局部表面分别到 Z = 3.8182 与 4.0000，叠入约 0.1818。整机 #1 / #4 三维重叠 141.242 mm³，#1 与控制板为 5.568 mm³，#4 与控制板为 27.952 mm³。上游 v4 的对应组合也分别约 140.310、5.436、27.952 mm³。上游第 96 实例为 v4 板，基座配准后和现用板仍有约 0.991 mm 位置差，PCB 与接口已随项目板位重定位。不得把原件相似性当作消除干涉的证据。先空试后槽、导向、隔柱、卡扣与 USB、电源插拔空间，确认实物采用压入还是螺钉连接。不得压过重合区。

**替换**　008 为 Seeed 互斥备选板，偏置四孔距 16.5 × 21，对应 Ø2.1 与 Ø3.6 段。改装应移除微雪 PCB 和两个接口，再复核实板、隔柱和接头，暂未完成 Seeed 实装验证。安装板 007 与 008 均不能作为通用控制器接口放行。

## 关节复核  /  Joint registration

flanges.csv 在各自舵机局部系下逐孔列出 J1 至 J4 的驱动与支承两面。内耳孔轴与盘面轴按实际变换后位置配对，法向量沿舵机 Z。背面间隙为负表示叠入。孔径按原始圆柱面量取，部分为开口弧。配准量不等于零件公差。

|位置|装接与首件停检|
|---|---|
|J1|几何孔轴最大径向偏心 0.202。若取 Ø3.0 光杆筛查，Ø3.2 名义单侧余量仅 0.10。检查基座、叉口、舵盘相位及座面，禁用螺钉拉正。005 壳体固定孔上下并非同轴。|
|J2 与 J3|打印件 Ø3.0 相对于 Ø3 光杆没有额外径向裕量。检查导向口、两耳内距、开口变形与线夹方向。机身固定位置分别落在 009 与 010 组成的座和 011 的远端座。|
|J3 机身|011 局部 +Z 排 C054 / C058 对应的机身轴线各偏约 0.0849 mm。在各孔中沿机身轴线用长 2.19 mm 的 Ø2.00 和 Ø1.90 试棒核查窄段，单孔与 011 重叠约 0.343 和 0.092 mm³。实际杆径、轴位和成形误差必须实测。试不通即停，禁止强锁、扩孔。试棒不列入 STEP 或采购。|
|J4|003 两耳净距 36.20，双盘面距 36.40，驱动端对齐时支承侧叠入约 0.20。06 页 B–B 取 J4 局部 Y = 0，D 放大 X = 5.50 处。壳体由 012 和 013 支承，分别核对 #12 与 #11、#14 的已有重叠。|
|J5|原始总装第 8 项是 SO100 v15，本图 003 为 SO101 独立版，体积差约 +39.503 mm³。先将 J5 置入 003 再接 J4，另一种实装次序为先空腕接 J4 再穿线装 J5。路径不同须重新核工具遮挡、插头和拆回顺序。|
|J6|详见对应末端分装。07 页仅将打印件按校准版 URDF 的 J6 角度重定位，腕部固定为 01 页的投影方位，便于比较。其体积数值引用同 J6 角的一期整臂抽样，图上省略舵机。并未把三幅相对姿态作为整机行程。|

**拆回与复验**　停控、卸载、支撑后断开驱动供电和数据。先记录臂别、盘位、接头及线夹。按实装记录由末端向底座分解，先释放绷紧的线束再拆连接，防丢背盘，螺钉按来源分袋。按 07 页复装，检查异常发热、反向、卡阻、滑牙、裂纹、夹手点及两端线束余量。每臂独立总线，自控制板依次接 J1 至 J6，不串接主从两臂。数据 USB 不能代替舵机电源，按铭牌批次核型号、电压、极性和供电能力，不确定时不接电。J5 软件范围不能证明带线可连续回转。仅在安全条件落实后按实机流程重校并逐轴小幅空载核对。

The mount uses the independent v2 geometry. Recheck PCB spacers, latch and port access. The J1 hole pattern has about 0.202 mm radial error. J3 case axes at C054 and C058 foul both trial pins. Gauge actual shanks and alignment. Do not force or enlarge. J4 has about 0.20 mm nominal rear-face overlap. Verify clamps, loom slack, disc seating and actual fasteners before any trial. Keep the two buses separate. Inspect unloaded and stop on any binding or unexpected response.

**投影复核**　完整 STEP 参与主视、右视、俯视和轴测消隐。主视计算中，内圆角出现一条异常样条，原始 X 下探至 -336.821，超出模型。复核 005 圆环面母圆半径 8.5、管半径 3 的两端点，检查顶面实际可见轮廓仍连续，并从 −Y 侧对该段做 41 条实体射线求交，前部 R10 柱面先于内圆角遮挡视线。正式图已将此隐藏段消隐，未改 STEP。取样记录在 inspection.json 的 first_sheet / projection_verification。FreeCAD 联动校核页可能保留内核对局部圆角产生的误线，校对该处以正式图和 STEP 为准。



## 主臂末端  /  Leader end

配套分装为 SO101-A03，整机为 SO101-A01。气球 16 对应 014 腕件，17 对应 015 手柄，18 对应 016 扳机。16 与 17 同属 gripper_link，均随 J5 滚转。15 为 J6 舵机，只有 18 接其输出盘转动。主臂专用件依据独立 STEP 和主臂 URDF，原始从臂总装没有这一组。

**装回建议**　支撑腕部，先按 A03 第 05 页停检。J6 与手柄均未装时仍有两处直送受阻。侧送、刀杆及退出空间核实后才可接合 16 和 J5。试合 17 与 16，再装 15，接 J5 至 J6 的线，避开扳机。固定 18 时只用输出面四个外圈位置，保持扳机环与握把分离。LeRobot 把手柄置于 J6 之前，Robonine 先合腕件与手柄，微雪照片把手柄放在扳机之后。优先按实际套件、工具遮挡和记录的工序复原。主臂 J6 简模保留背盘，LeRobot 与 Robonine 仅说明驱动盘，微雪另述背盘，实装须核对。

**停检位置**　先量 16 的 Z 37.95、41.85 候选面与 17 的 Z 38、41.75 候选面。不可强压或用螺钉拉正。沿手柄局部 (+0.95106, 0, −0.30902) 依次为 Ø4 通道、Ø2.2 孔与腕件 Ø1.2 底孔。核对头径、刀杆、同轴度、底孔成形与有效牙长。肩面到孔底约 10 mm，仅表示模型轴向距离。检查扳机两端、握把间隙、手指夹点与线束余量。

**拆回建议**　卸载、支撑、停控并断开驱动供电和数据。记录盘位和线夹方向后，先解除扳机四个外圈位置，释放 J5 至 J6 线缆，处理中心、盘和四颗机身件。自手柄斜孔退出紧固件并移去手柄，最后按核实过的工具路径解除腕件。即使已移走 J6 和手柄也不得强行直送。若实物为另一工序，按实装记录检查遮挡和支撑后逆序处理。

The handle stays with the wrist. The trigger alone follows J6. Check the supplied rear disc and the angled pilot. The handle and wrist solids overlap. Stop before forcing either the fit or the screw. Support and isolate before removal, record phases and inspect trigger clearance and cable routing.

## 抽样与干涉  /  Sampled contacts

L00 为当前校核姿态，另有 3 个离散姿态。poses.csv 的计数为一期整臂记录。contacts.csv 保留所属构型与本图构件相关的原始近邻和穿插数据。overlap 为 True 表示超过 0.000001 mm³ 的模型公共体积。included 表示双方均在本图范围内，upstream 表示另一方在母装配。以下为 L00 正体积对，其中本图内部 24 对。数值细差可能来自曲面积分及 STEP 转换，均应核对实件。校核不能替代连续运动检查。

|构件 A|构件 B|模型重叠 mm³|范围|
|---|---|---:|---|
|base_motor|mount|141.242320|included|
|motor4|wrist|37.803299|included|
|grip|handle|29.387004|included|
|mount|board|27.951651|included|
|base|motor1|24.399750|included|
|wrist_motor|motor4|20.330742|included|
|motor2|shoulder_motor|13.176977|included|
|motor6|grip|10.248981|included|
|motor5|wrist|8.808289|included|
|base_motor|motor1|6.190095|included|
|base_motor|board|5.567743|included|
|board|socket1|3.179888|included|
|board|socket2|3.179888|included|
|base_motor|base|1.655427|included|
|motor1|shoulder|1.648877|included|
|motor6|trigger|1.297810|included|
|shoulder_motor|shoulder|0.112215|included|
|motor3|upper|0.104212|included|
|motor2|shoulder|0.036440|included|
|forearm|wrist_motor|0.017505|included|
|motor3|forearm|0.016973|included|
|forearm|motor4|0.011661|included|
|motor2|upper|0.002462|included|
|motor5|grip|0.000492|included|

## 数据与查证  /  Traceability

1. 固定来源为 [TheRobotStudio SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100/tree/141aea7bcac2744d92998e30268c413202a56f96)。依据独立单件 STEP、校准版 URDF 与项目一期重建，校核姿态有别于上游 V4 原始姿态。
2. 工序及紧固件称谓参照 [LeRobot SO-101 固定文档](https://github.com/huggingface/lerobot/blob/7b8becc3678ce997f3ed942d2f46db538642b266/docs/source/so101.mdx#L231-L355)。对照 [Robonine](https://robonine.com/docs/so-arm101/)、[微雪套件](https://www.waveshare.net/wiki/SO-ARM100/101_%E5%A5%97%E4%BB%B6%E7%BB%84%E8%A3%85) 及 [原相机架螺母安装说明](https://github.com/TheRobotStudio/SO-ARM100/blob/141aea7bcac2744d92998e30268c413202a56f96/Optional/SO101_Wrist_Cam_Hex-Nut_Mount_32x32_UVC_Module/README.md#L20-L51)。资料差异须按所收套件复查。
3. inspection.json 记录 STEP 校核、视向、尺寸、局部切面和排版。dwg.json 与 freecad.json 分别记录 DWG 往返及 FreeCAD 重开。DWG/DXF 采用 A2 纸面毫米，各页横排、间隔 20 mm，原生尺寸经 DIMLFAC 换算。FCStd 保留矢量原图，另有联动校核页，复杂面识别可能有内核警告。目标 DWG 为 AutoCAD 2018，未在 AutoCAD 实机验证。几何核查请用匹配 STEP，重建后重新核验清单。
