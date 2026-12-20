# SO101-A02　从臂总装 / Follower assembly

R1　｜　公开资料复原　｜　设计评审与试验用　｜　无实物验证

**存在模型重叠，试装前须逐项复核。** 初次试验保持空载。不得以图示分解位移、校核姿态或离散抽样作为运动指令。未验证扭矩、强度、寿命、负载或连续全行程。未完成首件实测，禁止生产放行。

For design review and test. Existing model interferences remain. No physical build, rated load, torque, durability or continuous motion has been validated.

## 配套与坐标  /  Identity and frame

- 配套文件为 `SO101-A02.step`，SHA-256 为 `c1b224b4a39d73c6348f8dc2c8f3f9d6d73c3fe36c98253190f856487ec51ad7`。
- 母本为 `release/follower.step`，SHA-256 为 `c1b224b4a39d73c6348f8dc2c8f3f9d6d73c3fe36c98253190f856487ec51ad7`，直接使用一期整机文件，未重写字节。本图对应 22 个一级实例、150 个实体。按 `release/bom.csv` 中 follower 构型的行次编号，从 1 起计。A04 增补 23 号 plate_A。bom.csv 与图面气球使用同一份数据。
- 第一角法。主视从 −Y 看向工件，+X 侧的右视图在左，+Z 俯视图在下。每个局部视图 U 向右、V 向上、W 指向读者。基座支承面为 Z = 0，原点为 J1 轴在该面上的投影。参考外廓仅对当前校核姿态有效，不含线束、夹具和运动扫掠。
- assembly.json 保存装配位姿矩阵与分解位移。右手毫米系作用于列向量，世界点为 `pose × [x,y,z,1]`，分解时仅将前三个分量加上 `offset`，复位时去掉该位移。引线指向该实例的可见边。分解图保留姿态，虚线连接配对位置。位移仅为展示而设，不能据此推定实际拆装方向、顺序或碰撞安全。
- 图中括号内数值为核对尺寸。未注材料和公差按各单件图。打印件 PLA+ / FDM 与试装板 6061-T6 / CNC 均为项目试选。先去支撑毛刺、检查翘曲和孔口，照单件基准量座面、孔轴与包络，确认配件版本后试合。严禁自行补孔扩孔或强拉对正。

## 资料用量与换件边界  /  Hardware and limits

fasteners.csv 独立列示资料推算，STEP 中单列结构螺钉实例数为 0，板卡内部造型不拆计，线束、桌夹和工具亦不计入 BOM。本图覆盖工序估计 M2×6 共 24 颗，M3×6 中心 6 颗、外圈 44 颗，外挂候选 M3×8 为 0 颗。J5 外圈归入末端分装，J5 中心归入整机前段。整机已包含分装相同位置，不得相加。板卡紧固件、隔柱、相机与备件另核。M2 为装配资料的名称，可能对应自攻形式。上游 V4 的 #11 至 #34 为英制自攻占位，#35 至 #78 为 44 枚 M3×6 外圈，另示 J5 中心 #95，不代表本项目完整用量。以实件核对头形、牙型、有效长度、工具和允许扭矩。

STS3215_03a 为替代单实体简模。公开整机 #84 至 #89 含无效体，项目以独立简模替换并按孔组定相，仅 J5 去掉背环。壳体和盘在 STEP 中合为一个模型。打印件 Ø3.2 与舵盘简模 Ø2.5、名义节圆 Ø14 只用于 J5 和 J6 的图纸核对，部分座孔为开口弧。F-J5 解除整个从臂末端，连 J6 与固定指一起取下。F-J6 仅解除活动爪，保留 J6 与固定指。须核实凸台、止口、孔位相位、端面、旋向、螺纹、孔深和运动干涉。两个换爪接口均待实测，禁止生成转接件。

Hardware counts are document estimates. No structural screw is a separate STEP occurrence. Confirm all supplied fasteners, machining conditions and actual disc geometry before trial. Both tool-change interfaces remain on hold.


## J5 外圈停检  /  J5 outer pattern on hold

**位置 16 的 C049 与 C051 直送受阻。** 001 在负 X 侧既有近端壁面，又有远端指部。Ø6 的两个区段分开列示，不能将两者之间统算为干涉。即使 J6、活动爪、螺母与外挂均未装，近端仍与 Ø1.2 试棒相交。 先停在预装前，核实侧送或其他实际进退路径、螺钉头和刀杆空间、转动与退出余量。路径未证实，禁止强送、削壁、扩孔或据此指定工具。对侧 C056、C058 未见正体积重叠，Ø6 与名义孔径相等，零重叠不保证间隙。

仅取 SO101-001 单件，用单件局部坐标。各试棒从扩口台阶向 +Z 让开 0.001 mm，范围 Z 3.950706 至 133.950706。+Z 为检验圆柱延伸方向，未定义装入或拆出轨迹。两列坐标及区间为 mm，三列体积为 mm³。见 SO101-A04 第 05 页，左表列出三维相交量，剖面只反映切中部分。

|扩口|X|Y|Ø6|Ø2|Ø1.2|Ø6 局部 Z 区间|
|---|---:|---:|---:|---:|---:|---|
|C049|-4.94975|-5.16796|12.923155|0.515724|0.061993|36.699706..38.000000 / 95.375000..97.005476|
|C051|-4.94975|+4.73153|12.970264|0.515724|0.061993|36.699706..38.000000 / 95.375000..98.710167|
|C056|+4.94975|-5.16796|0.000000|0.000000|0.000000|—|
|C058|+4.94975|+4.73153|0.000000|0.000000|0.000000|—|

j5-access.csv 记录 12 次只读实体布尔试验、各连通区段的包络及默认积分体积。另用积分容差 1e−7 复核，最大体积差 0.000123 mm³。试棒只作遮挡筛查，不进 STEP、不列采购。

Both −X positions are blocked even with J6 removed. Stop before assembly. Side entry, actual driver clearance and withdrawal remain unverified. The +X positions show no positive-volume overlap on the isolated print. No working clearance or physical tool is approved.


## 底座及板卡  /  Base and controls

**支承**　005 的参考包络为 87 × 110.925 × 72。底部承力面为多条筋。按实物复核桌厚、局部平整度、支承筋、夹持面、夹具行程、全臂稳定性与运动空间。每臂双夹，拆卸时保持支承至最后。禁止将板卡四孔当作桌面固定孔。

**朝向与版本**　位置 4 为微雪安装板 007 单件 v2。局部 Z = 0 面朝 PCB，Z = 4 为卡扣面，Z = 7.60 为扣顶。第 18 项为含 125 个实体的板卡总成，接口另列 19 与 20，分列为核对实例，不指示拆焊。PCB 基材 Z −3.60 至 −2.00，板件整体包络约 Z −14.60 至 +4.00。板与安装板以隔柱连接。04 页 A–A 沿安装板 Y = 14 剖切，按实部件截取基材、两隔柱、安装板及 006。未切入的电子元件在板侧正投影识别。基材、隔柱及板卡自带的头部造型均留在原总成内，不作为散装紧固件另计。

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



## 从臂末端与外挂  /  Follower end and adapter

SO101-A02 为无板基线，保留两枚螺母。SO101-A04 取从臂试装 A 构型的末端，气球 23 为新增 004 板。只许一款板占用该位置，A 为 004，B 为 017。018 是同工艺试片，不装臂。螺母 21、22 沿用公开总装实例 80、81，名称分别为 DIN 555 M3 与 DIN 934 M3×0.5，模型均厚 2.4、对边 5.5。实物标准、对边、倒角、螺距、材质待查。无板时检查防脱，禁止留有游离件。

**装回建议**　气球 16 的固定指与腕件为一件。按 A04 第 05 页停检。未装 J6 仍有两处直送受阻。先核实侧送、刀杆和退出空间，确认可达后才可将 16 接至上游 J5 单盘。由内侧预装 21、22，查六方就座、防转和同轴。确认螺母未移位后安装 15，接 J5 至 J6 的线并装双盘，中心螺钉只放驱动端。活动爪 17 沿导向跨两盘，双耳各检查四个外圈位置。先核空载开合、线束与两端止挡。试片合格后方可测量板件与 F-ADD 的贴合。同一位置只试一板，沉孔朝外，螺钉从板侧向腕件。若后补螺母，应先卸载、支撑并断开供电和数据，按上游相机架说明可将 J6 连同活动爪一起退出，禁止硬塞进 Ø3.2 小孔。

**叠厚与径向风险**　F-ADD 原点位于两个机侧孔轴与贴合面交点的中点，局部 X 顺孔组，+Y 向指尖，+Z 出腕面。孔心 X = ±4.05，机侧 Ø3.2，六角槽对边 5.6、深 3.3，板侧 Ø3.3 配 Ø5.4 深 2 的圆柱沉孔。两板名义厚度同为 4。按拟用头下长 8，名义伸出为 8 − (4 − 2) − 3.5 − 2.4 = +0.10。仅改变台阶 1.90 至 2.10 和腕壁 3.40 至 3.60，得到 −0.10 至 +0.30。实际钉长、螺母厚度、倒角、圆角、涂层和有效牙段未计，可能欠伸。不得直接换长，需重新测 J6、活动爪与线束间隙。

头径试筛上限 5.20，沉孔下限 5.40，单侧名义裕量 0.10。孔距与高度的候选极限单侧错位 0.065、0.080，合成为 0.103 左右，尚未计入沉孔偏心。最差组合装配性未证实，不得强拧拉正。M3×8 仅为借用原始相机架的试配假设，禁止据此采购或认定紧固可靠。

**模型范围**　A 与 B 分别在 F00 加 27 个离散抽样中均未新增正体积重叠，板至活动爪最小 1.517，候选杆至 J6 最小 0.900。只计算 Ø3×8 直杆和 Ø4×40 直工具，杆与螺母旋合区豁免。未模拟头部、批头外形、斜插、人手、线束和载荷。原模型的 J6 与腕件、活动爪重叠保留。A04 另附 clearances.csv，数值源自整臂 fit_A 的校核，含本分装范围外的上游构件。

**拆回建议**　卸载、支撑并断开供电与数据。先移除外挂和线缆，托住活动爪后分侧解开八颗外圈件，收好支承盘，再拆驱动中心和盘。释放 J5 至 J6 接头及四颗机身件，收存 J6 与螺母，按核实过的工具路径解除 16 与 J5 间的四颗外圈件。即使已移走 J6 也不得强行直送。复装时先读回原 ID，按实机流程重校被拆动的关节。

A02 is the bare-arm baseline. A04 adds A only at the end. Install the two hex nuts from inside before placing J6. Remove the plate before dismantling. The nominal +0.10 mm screw projection may fall to −0.10 mm. Confirm engagement, head clearance, tool access and retention on hardware. No load rating or swept-path clearance has been established.

## 抽样与干涉  /  Sampled contacts

F00 为当前校核姿态，另有 27 个离散姿态。poses.csv 的计数为一期整臂记录。contacts.csv 保留所属构型与本图构件相关的原始近邻和穿插数据。overlap 为 True 表示超过 0.000001 mm³ 的模型公共体积。included 表示双方均在本图范围内，upstream 表示另一方在母装配。以下为 F00 正体积对，其中本图内部 23 对。数值细差可能来自曲面积分及 STEP 转换，均应核对实件。校核不能替代连续运动检查。

|构件 A|构件 B|模型重叠 mm³|范围|
|---|---|---:|---|
|base_motor|mount|141.242320|included|
|motor4|wrist|37.803299|included|
|mount|board|27.951651|included|
|base|motor1|24.399750|included|
|wrist_motor|motor4|20.330742|included|
|motor2|shoulder_motor|13.176977|included|
|motor6|finger|10.253340|included|
|motor5|wrist|8.808289|included|
|base_motor|motor1|6.190095|included|
|base_motor|board|5.567743|included|
|board|socket1|3.179888|included|
|board|socket2|3.179888|included|
|base_motor|base|1.655427|included|
|motor1|shoulder|1.648877|included|
|shoulder_motor|shoulder|0.112215|included|
|motor3|upper|0.104212|included|
|motor2|shoulder|0.036440|included|
|forearm|wrist_motor|0.017505|included|
|motor3|forearm|0.016973|included|
|forearm|motor4|0.011661|included|
|motor6|jaw|0.004457|included|
|motor2|upper|0.002462|included|
|motor5|finger|0.000855|included|

## 数据与查证  /  Traceability

1. 固定来源为 [TheRobotStudio SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100/tree/141aea7bcac2744d92998e30268c413202a56f96)。依据独立单件 STEP、校准版 URDF 与项目一期重建，校核姿态有别于上游 V4 原始姿态。
2. 工序及紧固件称谓参照 [LeRobot SO-101 固定文档](https://github.com/huggingface/lerobot/blob/7b8becc3678ce997f3ed942d2f46db538642b266/docs/source/so101.mdx#L231-L355)。对照 [Robonine](https://robonine.com/docs/so-arm101/)、[微雪套件](https://www.waveshare.net/wiki/SO-ARM100/101_%E5%A5%97%E4%BB%B6%E7%BB%84%E8%A3%85) 及 [原相机架螺母安装说明](https://github.com/TheRobotStudio/SO-ARM100/blob/141aea7bcac2744d92998e30268c413202a56f96/Optional/SO101_Wrist_Cam_Hex-Nut_Mount_32x32_UVC_Module/README.md#L20-L51)。资料差异须按所收套件复查。
3. inspection.json 记录 STEP 校核、视向、尺寸、局部切面和排版。dwg.json 与 freecad.json 分别记录 DWG 往返及 FreeCAD 重开。DWG/DXF 采用 A2 纸面毫米，各页横排、间隔 20 mm，原生尺寸经 DIMLFAC 换算。FCStd 保留矢量原图，另有联动校核页，复杂面识别可能有内核警告。目标 DWG 为 AutoCAD 2018，未在 AutoCAD 实机验证。几何核查请用匹配 STEP，重建后重新核验清单。
