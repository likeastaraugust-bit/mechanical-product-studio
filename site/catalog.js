// Generated from catalog.json and files.json
window.MPS = {
  "workflows": [
    {
      "id": "arm",
      "skill": "mechanical-product-studio",
      "name": "机械臂与配件",
      "short": "机械臂",
      "tag": "ARM",
      "summary": "复原主从臂装配，核对法兰、夹爪和外挂件的安装接口。",
      "focus": "安装面 · 孔组 · 紧固顺序",
      "stages": [
        [
          "选一套能看清连接关系的总成",
          "产品名录、手册、现有模型和改装目标。",
          "按型号核对资料，再按展示和开发价值推荐产品及零件，列出缺口和工作量。",
          "可勾选总成、样件和交付格式的选择表。",
          "你来决定范围。选中多套时，也只先做一个样件。",
          "site/selection.svg",
          "选择表局部 · 示例数据"
        ],
        [
          "让同一零件在各份文件中对得上",
          "同版图纸、STEP、接口数据和选定清单。",
          "给每个零件实例编号，核对安装面、孔距与姿态。自研改进件另存版本。",
          "装配模型、物料清单与接口待测项。",
          "只有照片时，可说明可见外形，不能据此确定内部结构或公差。",
          "examples/so101/process/images/overview.png",
          "SO-101 · 总装与实例清单"
        ],
        [
          "拆解动作也要有先后顺序",
          "已经定位的零件、安装依据和运动约束。",
          "把紧固件与连接面对应，检查各步移动方向、工具空间和零件间隙。",
          "可选交互拆装、自动演示与 MP4。",
          "爆炸图展示零件关系。实际能否沿该路径装入，还需单独验证。",
          "examples/so101/process/images/exploded.png",
          "SO-101 · 分解视图"
        ],
        [
          "从三维接口追到二维尺寸",
          "同版模型、图号、设计要求与配套件。",
          "投影并剖切关键连接处，标注基准、尺寸和有依据的公差，核对紧固件规格。",
          "按需交付 PDF、DXF 和 DWG 图纸。",
          "参考图需要补齐工程定义。规格未核实的紧固件单列为候选。",
          "examples/so101/process/images/SO101-A04-03.png",
          "SO-101 · A04 末端连接剖面"
        ],
        [
          "逐件打开，发现问题就返修",
          "封存的样件、原始依据和核验记录。",
          "独立审阅者核对几何、动作与图纸，读回文件。图册取最低页分，返修后重新封存、复审。",
          "通过的样件包、评审记录及待测清单。",
          "每件至少 90 分、证据齐全且无阻断项才通过。数字评审不等于生产放行。",
          "examples/so101/process/images/SO101-001-02.png",
          "SO-101 · 固定夹爪修订图"
        ]
      ],
      "prompt": "读取名录和模型，推荐机械臂及配件，列出值得建模、演示和出图的零件。优先核对末端安装面、孔距及紧固件。",
      "files": [
        [
          "SKILL.md",
          "工作流入口",
          "说明适用场景、资料优先级和每个阶段的操作顺序。规定什么时候要等你选范围，什么时候必须停下来等批量批准。",
          "12345"
        ],
        [
          "agents/openai.yaml",
          "界面配置",
          "设置 Codex 中显示的技能名称、简介和默认提问。",
          "1"
        ],
        [
          "references/run.md",
          "运行说明",
          "列出运行环境、名录格式和各阶段命令，说明如何从已有批次续作。",
          "12345"
        ],
        [
          "references/production.md",
          "制作规则",
          "定义资料等级、实例编号和装配要求，约定动画、模型与工程图的制作方法。",
          "234"
        ],
        [
          "references/review.md",
          "评审规则",
          "定义逐件评分、逐页检查、阻断条件以及返修后如何重新核验。",
          "5"
        ],
        [
          "scripts/flow.py",
          "流程控制",
          "导入名录、生成选择表、锁定样件范围，检查交付文件、评审状态与批量批准记录。",
          "12345"
        ],
        [
          "scripts/render.py",
          "成果生成",
          "读取已定位的 STEP 和装配清单，按勾选格式调用相应工具，汇总核验结果。",
          "2345"
        ],
        [
          "scripts/native.py",
          "三维源文件",
          "在 FreeCAD 中写入零件和依据，重新打开 FCStd 文件，检查实体数量、有效性和体积。",
          "25"
        ],
        [
          "scripts/media.py",
          "交互与视频",
          "准备显示网格与动作信息，生成离线拆装页面，调用浏览器检查效果并按需录制。",
          "35"
        ],
        [
          "scripts/projection.py",
          "几何投影",
          "计算正投影、可见线、隐藏线和剖切轮廓，为标注提供几何依据。",
          "4"
        ],
        [
          "scripts/sheets.py",
          "参考图生成",
          "把投影和尺寸放进图幅，生成 DXF 与 PDF 参考图。工程定义需要再按项目补齐。",
          "4"
        ],
        [
          "scripts/requirements.txt",
          "运行依赖",
          "记录 Python 依赖与版本范围，包括 Excel 读取、CAD 处理、浏览器和 PDF 核验工具。",
          "12345"
        ],
        [
          "scripts/dwg/adapter.py",
          "DWG 适配",
          "将 DXF 转为 2018 兼容的 DWG，再用独立读取工具检查转换结果。",
          "45"
        ],
        [
          "scripts/dwg/bootstrap.py",
          "工具准备",
          "在 Apple Silicon Mac 上准备指定版本的转换与读回工具，供后续批次复用。",
          "45"
        ],
        [
          "scripts/dwg/Bridge.csproj",
          "转换项目",
          "定义 .NET 桥接程序的编译配置和 CAD 库依赖。",
          "4"
        ],
        [
          "scripts/dwg/Program.cs",
          "格式转换",
          "用 ACadSharp 读入 DXF、检查格式与单位并写出 DWG。",
          "4"
        ],
        [
          "scripts/dwg/ACadSharp.LICENSE.txt",
          "组件许可",
          "保留 CAD 读写库 ACadSharp 的许可和版权信息。",
          "4"
        ],
        [
          "scripts/dwg/CSUtilities.LICENSE.txt",
          "组件许可",
          "保留桥接程序依赖 CSUtilities 的许可和版权信息。",
          "4"
        ],
        [
          "assets/choose.html",
          "选择表模板",
          "展示推荐理由、待核项和预计工作量。选择总成、指定一个样件并勾选交付格式。",
          "1"
        ],
        [
          "assets/studio.html",
          "拆装模板",
          "承载三维画面、零件列表与拆装步骤。每个项目填入自己的几何和运动数据。",
          "3"
        ],
        [
          "assets/vendor.min.js",
          "离线依赖",
          "为拆装模板提供本地三维渲染与数据解压能力。",
          "3"
        ],
        [
          "assets/three.txt",
          "组件许可",
          "保留 Three.js 三维渲染库的版权与许可。",
          "3"
        ],
        [
          "assets/fflate.txt",
          "组件许可",
          "保留 fflate 数据压缩库的版权与许可。",
          "3"
        ],
        [
          "scripts/quality.py",
          "几何与来源核验",
          "读回 STEP 全部根、网格和 DXF 尺寸，追溯材料冲突、修复副本及 URDF 引用。",
          "245"
        ]
      ]
    },
    {
      "id": "hand",
      "skill": "dexterous-hand-studio",
      "name": "灵巧手与关节模组",
      "short": "灵巧手",
      "tag": "HAND",
      "summary": "从手型和指节转轴开始，分析五指联动、手背驱动与同轴关节。",
      "focus": "运动链 · 驱动布置 · 传动比",
      "stages": [
        [
          "确定要验证的动作和接口",
          "手型、左右手、手腕接口、目标动作和驱动资料。",
          "分别列出整手、单指和关节模组，核对活动轴和驱动通道。",
          "附资料缺口和交付项的选择表。",
          "先选一套功能总成。驱动信息不足时标为待测。",
          "site/selection.svg",
          "名录选择表 · 示例数据"
        ],
        [
          "沿着转轴搭起一只手",
          "掌宽、各指轴距、拇指基准、限位及零件尺寸。",
          "从掌架定位各指根部，再把子关节和指节逐级连接，统一编号与零位。",
          "整手 STEP、零件清单和运动描述。",
          "参考手型与目标产品分开记录，不能用概念样件代填厂商参数。",
          "examples/dh16/sample/open.png",
          "DH16 R1 · 五指张开"
        ],
        [
          "把手势和动力路径分开检查",
          "运动链、驱动位置、传动比和装配顺序。",
          "先看手背机组怎样带动五指，再单独检查同轴模组的输入、减速与输出。",
          "整手动作、分解动画和关节剖视。",
          "R2 和 J1 演示两种独立的驱动设计。",
          "examples/dh16/v2/cover.jpg",
          "DH16 R2 · 手背驱动"
        ],
        [
          "分别标明固定端和输出端",
          "关节轴线、端面、安装孔组和配合件。",
          "对照固定支架与活动指节，标明孔向、定位基准及设计间隙。",
          "可编辑接口图和 PDF 评审图。",
          "这是原创样件的设计参数。替换模组后要重新核对孔系与轴向尺寸。",
          "site/j1-interface.png",
          "J1 · 同轴模组接口图"
        ],
        [
          "核验装入路径和运动关系",
          "同版总装、关节参数、姿态样本和读回记录。",
          "复查齿轮相位、支架间隙、装入次序和指定姿态下的实体干涉。",
          "分项检查记录和实物待测清单。",
          "离散姿态通过不代表整个轨迹无碰撞。还需实测回差、温升和承载。",
          "examples/dh16/j1/cover.jpg",
          "J1 · 传动与支承结构"
        ]
      ],
      "prompt": "读取手型、关节和电机资料，推荐一套整手或单指样件，区分驱动通道与运动轴，列出固定端、输出端和待测项。",
      "files": [
        [
          "SKILL.md",
          "工作流入口",
          "说明适用场景、资料优先级和每个阶段的操作顺序。规定什么时候要等你选范围，什么时候必须停下来等批量批准。",
          "12345"
        ],
        [
          "agents/openai.yaml",
          "界面配置",
          "设置 Codex 中显示的技能名称、简介和默认提问。",
          "1"
        ],
        [
          "references/run.md",
          "运行说明",
          "列出运行环境、名录格式和各阶段命令，说明如何从已有批次续作。",
          "12345"
        ],
        [
          "references/production.md",
          "制作规则",
          "定义资料等级、实例编号和装配要求，约定动画、模型与工程图的制作方法。",
          "234"
        ],
        [
          "references/review.md",
          "评审规则",
          "定义逐件评分、逐页检查、阻断条件以及返修后如何重新核验。",
          "5"
        ],
        [
          "scripts/flow.py",
          "流程控制",
          "导入名录、生成选择表、锁定样件范围，检查交付文件、评审状态与批量批准记录。",
          "12345"
        ],
        [
          "scripts/render.py",
          "成果生成",
          "读取已定位的 STEP 和装配清单，按勾选格式调用相应工具，汇总核验结果。",
          "2345"
        ],
        [
          "scripts/native.py",
          "三维源文件",
          "在 FreeCAD 中写入零件和依据，重新打开 FCStd 文件，检查实体数量、有效性和体积。",
          "25"
        ],
        [
          "scripts/media.py",
          "交互与视频",
          "准备显示网格与动作信息，生成离线拆装页面，调用浏览器检查效果并按需录制。",
          "35"
        ],
        [
          "scripts/projection.py",
          "几何投影",
          "计算正投影、可见线、隐藏线和剖切轮廓，为标注提供几何依据。",
          "4"
        ],
        [
          "scripts/sheets.py",
          "参考图生成",
          "把投影和尺寸放进图幅，生成 DXF 与 PDF 参考图。工程定义需要再按项目补齐。",
          "4"
        ],
        [
          "scripts/requirements.txt",
          "运行依赖",
          "记录 Python 依赖与版本范围，包括 Excel 读取、CAD 处理、浏览器和 PDF 核验工具。",
          "12345"
        ],
        [
          "scripts/dwg/adapter.py",
          "DWG 适配",
          "将 DXF 转为 2018 兼容的 DWG，再用独立读取工具检查转换结果。",
          "45"
        ],
        [
          "scripts/dwg/bootstrap.py",
          "工具准备",
          "在 Apple Silicon Mac 上准备指定版本的转换与读回工具，供后续批次复用。",
          "45"
        ],
        [
          "scripts/dwg/Bridge.csproj",
          "转换项目",
          "定义 .NET 桥接程序的编译配置和 CAD 库依赖。",
          "4"
        ],
        [
          "scripts/dwg/Program.cs",
          "格式转换",
          "用 ACadSharp 读入 DXF、检查格式与单位并写出 DWG。",
          "4"
        ],
        [
          "scripts/dwg/ACadSharp.LICENSE.txt",
          "组件许可",
          "保留 CAD 读写库 ACadSharp 的许可和版权信息。",
          "4"
        ],
        [
          "scripts/dwg/CSUtilities.LICENSE.txt",
          "组件许可",
          "保留桥接程序依赖 CSUtilities 的许可和版权信息。",
          "4"
        ],
        [
          "assets/choose.html",
          "选择表模板",
          "展示推荐理由、待核项和预计工作量。选择总成、指定一个样件并勾选交付格式。",
          "1"
        ],
        [
          "assets/studio.html",
          "拆装模板",
          "承载三维画面、零件列表与拆装步骤。每个项目填入自己的几何和运动数据。",
          "3"
        ],
        [
          "assets/vendor.min.js",
          "离线依赖",
          "为拆装模板提供本地三维渲染与数据解压能力。",
          "3"
        ],
        [
          "assets/three.txt",
          "组件许可",
          "保留 Three.js 三维渲染库的版权与许可。",
          "3"
        ],
        [
          "assets/fflate.txt",
          "组件许可",
          "保留 fflate 数据压缩库的版权与许可。",
          "3"
        ],
        [
          "references/drive.md",
          "驱动方案",
          "区分 R2 手背驱动和 J1 同轴关节，列出复现命令、验证项目和待测量。",
          "2345"
        ],
        [
          "references/hand.md",
          "手型参数",
          "定义手掌、指节和拇指运动基准，说明如何重建 DH16 样件。",
          "12345"
        ],
        [
          "assets/right.json",
          "右手样件参数",
          "提供 R1 的基准参数。新手型需另核掌宽、轴距和关节限位。",
          "12"
        ],
        [
          "assets/hand.html",
          "手部交互模板",
          "显示手势、关节运动和分解结构。",
          "3"
        ],
        [
          "scripts/atlas.py",
          "手部图册",
          "生成指节及连接件的参考图册。",
          "4"
        ],
        [
          "scripts/check_hand.py",
          "手型核验",
          "复核整手模型、手势与图册。",
          "5"
        ],
        [
          "scripts/film.py",
          "手部视频",
          "按动作顺序录制手部演示。",
          "3"
        ],
        [
          "scripts/hand.py",
          "参数化五指",
          "生成掌架、指节和铰接关系，输出装配和运动描述。",
          "23"
        ],
        [
          "scripts/quality.py",
          "几何与来源核验",
          "读回 STEP 全部根、网格和 DXF 尺寸，追溯材料冲突、修复副本及 URDF 引用。",
          "245"
        ]
      ]
    },
    {
      "id": "robot",
      "name": "人形机器人",
      "short": "人形机器人",
      "skill": "humanoid-robot-studio",
      "tag": "HUMANOID",
      "summary": "沿整机运动链拆解双臂和双腿，再查分件图、腕部快换与双臂插轴。",
      "focus": "整机配置 · 运动学 · 工艺追溯",
      "prompt": "盘点整机资料，按型号锁定结构树和单机用量，选一个能核实接口并做改参对照的总成。",
      "stages": [
        [
          "先确定整机配置",
          "整机型号、物料表、运动链和公开许可。",
          "对照 RP1.3.4 七轴双臂与运控头配置。把连杆、装配实例、制造料号和采购量分开。",
          "29 个运动连杆、142 个制造料号及资料缺口。",
          "运动模型与原厂制造资料分版本保留。",
          "examples/rp1/body/web/cover.jpg",
          "RP1 · 以骨盆为基准的整机示意"
        ],
        [
          "从骨盆到腕端",
          "各关节的父子关系、轴线、零位和角度范围。",
          "装配树按中轴、双臂和双腿分组。腕部以原厂两件核对孔位，自研快换另建试配总成。",
          "整机示意 GLB、腕部装配 STEP 与实例物料表。",
          "示意外壳不能提供加工尺寸。",
          "examples/rp1/body/web/exploded.jpg",
          "分级展开 · 先看双臂，再看腰腿和各连杆"
        ],
        [
          "区分拆装、步态和双臂作业",
          "轴序和限位、步态与工位各 121 帧。",
          "拆装按层级分开连杆，运动根据关节轨迹求位姿。在工位切换到局部视角，观察左扶右插。",
          "五种工作台视图、动作表和 36 秒导览。",
          "只校验运动学，不据此驱动实机。",
          "examples/rp1/body/web/work.jpg",
          "双臂插轴 · 工具偏移和夹具为演示假设"
        ],
        [
          "查原件图，再改接口",
          "制造表、同版 STEP、材料和表面处理证据。",
          "查 140 页分件参考图，对照 A03 沉座前后的螺钉头空间及盖板余厚。",
          "可检索的历史图册，另附腕部总装与五种关键件工程图。",
          "缺件、冲突与修复候选分开记录。",
          "examples/rp1/images/detail.png",
          "局部工程案例 · A03 沉座盖板"
        ],
        [
          "按版本检查并发布",
          "封存的模型、图纸、演示、授权及校验记录。",
          "抽查运动与干涉，独立复核腕部样件，在仓库外解压复建，核实网站链接和资源边界。",
          "样件逐项评分、整机展示检查和未解决项。",
          "腕部评审只覆盖本版 33 份文件，整机和工位各有验证边界。",
          "examples/rp1/images/flat.jpg",
          "平盖试配 · 红色为局部实体交集"
        ]
      ],
      "files": [
        [
          "SKILL.md",
          "工作流入口",
          "说明适用场景、资料优先级和每个阶段的操作顺序。规定什么时候要等你选范围，什么时候必须停下来等批量批准。",
          "12345"
        ],
        [
          "agents/openai.yaml",
          "界面配置",
          "设置 Codex 中显示的技能名称、简介和默认提问。",
          "1"
        ],
        [
          "references/run.md",
          "运行说明",
          "列出运行环境、名录格式和各阶段命令，说明如何从已有批次续作。",
          "12345"
        ],
        [
          "references/production.md",
          "制作规则",
          "定义资料等级、实例编号和装配要求，约定动画、模型与工程图的制作方法。",
          "234"
        ],
        [
          "references/review.md",
          "评审规则",
          "定义逐件评分、逐页检查、阻断条件以及返修后如何重新核验。",
          "5"
        ],
        [
          "scripts/flow.py",
          "流程控制",
          "导入名录、生成选择表、锁定样件范围，检查交付文件、评审状态与批量批准记录。",
          "12345"
        ],
        [
          "scripts/render.py",
          "成果生成",
          "读取已定位的 STEP 和装配清单，按勾选格式调用相应工具，汇总核验结果。",
          "2345"
        ],
        [
          "scripts/native.py",
          "三维源文件",
          "在 FreeCAD 中写入零件和依据，重新打开 FCStd 文件，检查实体数量、有效性和体积。",
          "25"
        ],
        [
          "scripts/media.py",
          "交互与视频",
          "准备显示网格与动作信息，生成离线拆装页面，调用浏览器检查效果并按需录制。",
          "35"
        ],
        [
          "scripts/projection.py",
          "几何投影",
          "计算正投影、可见线、隐藏线和剖切轮廓，为标注提供几何依据。",
          "4"
        ],
        [
          "scripts/sheets.py",
          "参考图生成",
          "把投影和尺寸放进图幅，生成 DXF 与 PDF 参考图。工程定义需要再按项目补齐。",
          "4"
        ],
        [
          "scripts/requirements.txt",
          "运行依赖",
          "记录 Python 依赖与版本范围，包括 Excel 读取、CAD 处理、浏览器和 PDF 核验工具。",
          "12345"
        ],
        [
          "scripts/dwg/adapter.py",
          "DWG 适配",
          "将 DXF 转为 2018 兼容的 DWG，再用独立读取工具检查转换结果。",
          "45"
        ],
        [
          "scripts/dwg/bootstrap.py",
          "工具准备",
          "在 Apple Silicon Mac 上准备指定版本的转换与读回工具，供后续批次复用。",
          "45"
        ],
        [
          "scripts/dwg/Bridge.csproj",
          "转换项目",
          "定义 .NET 桥接程序的编译配置和 CAD 库依赖。",
          "4"
        ],
        [
          "scripts/dwg/Program.cs",
          "格式转换",
          "用 ACadSharp 读入 DXF、检查格式与单位并写出 DWG。",
          "4"
        ],
        [
          "scripts/dwg/ACadSharp.LICENSE.txt",
          "组件许可",
          "保留 CAD 读写库 ACadSharp 的许可和版权信息。",
          "4"
        ],
        [
          "scripts/dwg/CSUtilities.LICENSE.txt",
          "组件许可",
          "保留桥接程序依赖 CSUtilities 的许可和版权信息。",
          "4"
        ],
        [
          "assets/choose.html",
          "选择表模板",
          "展示推荐理由、待核项和预计工作量。选择总成、指定一个样件并勾选交付格式。",
          "1"
        ],
        [
          "assets/studio.html",
          "拆装模板",
          "承载三维画面、零件列表与拆装步骤。每个项目填入自己的几何和运动数据。",
          "3"
        ],
        [
          "assets/vendor.min.js",
          "离线依赖",
          "为拆装模板提供本地三维渲染与数据解压能力。",
          "3"
        ],
        [
          "assets/three.txt",
          "组件许可",
          "保留 Three.js 三维渲染库的版权与许可。",
          "3"
        ],
        [
          "assets/fflate.txt",
          "组件许可",
          "保留 fflate 数据压缩库的版权与许可。",
          "3"
        ],
        [
          "scripts/quality.py",
          "几何与来源核验",
          "读回 STEP 全部根、网格和 DXF 尺寸，追溯材料冲突、修复副本及 URDF 引用。",
          "245"
        ],
        [
          "references/import.md",
          "整机导入与迁移",
          "说明独立练习件、运动输入、局部迁移的执行步骤和验证边界。",
          "12345"
        ],
        [
          "scripts/robot_input.py",
          "机型资料盘点",
          "逐项记录来源、文件摘要、实体及运动链。核对关节轴、限位、顺序与工具位置。",
          "1235"
        ],
        [
          "scripts/robot_input_test.py",
          "迁移回归",
          "用不同轴序、越限和丢失网格等情况检验整机导入与工作流。",
          "35"
        ],
        [
          "scripts/robot_input_practice.py",
          "独立练习件",
          "用参数生成固定轴、摇臂与示教动作，出图并封存。",
          "2345"
        ],
        [
          "assets/practice/catalog.csv",
          "练习名录",
          "小关节的名称与型号。",
          "1"
        ],
        [
          "assets/practice/hinge.urdf.in",
          "关节树模板",
          "定义关节、零位和工具偏移。",
          "23"
        ],
        [
          "assets/practice/motion.js",
          "练习运动页",
          "离线查看关节动作，与逐步拆装独立。",
          "3"
        ],
        [
          "assets/practice/trace.csv",
          "采样动作",
          "用于检查摇臂端点位置的运动输入。",
          "35"
        ],
        [
          "references/showcase.md",
          "整机案例交接",
          "从整机进入局部样件和历史图册，分清原始资料、运动演示、工程审阅与发布范围。",
          "12345"
        ]
      ]
    }
  ],
  "cases": [
    {
      "id": "so101",
      "workflow": "arm",
      "name": "SO-101 主从臂",
      "version": "SO-101  /  R1 + I1",
      "page": "studio.html",
      "viewer": "examples/so101/results/arm/index.html",
      "cover": "examples/so101/process/images/pair.png",
      "publish": [
        "examples/so101"
      ],
      "summary": "从主从联动到两枚预埋螺母，追踪一次末端装配。",
      "note": "全臂 R1 用于教学。固定爪、外挂板和末端装配请参阅 I1 工业图，保留原版与改进版的差异。",
      "modes": [
        [
          "从臂总装",
          "examples/so101/results/arm/index.html#view=overview&role=follower",
          "点选一个零件，查看实例编号和关联图纸。"
        ],
        [
          "末端分解",
          "examples/so101/results/arm/index.html#view=explode&role=follower&plate=A&scope=end",
          "移动爆炸滑块，观察末端零件怎样分离，再将它们复位。"
        ],
        [
          "预放螺母",
          "examples/so101/results/arm/index.html#view=steps&role=follower&plate=A&step=F02",
          "从工序 F02 开始，看看两枚螺母为什么要先于舵机放入。"
        ],
        [
          "主从联动",
          "examples/so101/results/arm/index.html#view=motion&role=both",
          "播放动作，对比主臂和从臂的关节姿态。"
        ],
        [
          "板图对照",
          "examples/so101/results/arm/index.html#view=draw&sheet=004&reader=both",
          "对照教学图 004 与模型。查看修订后的 CAD 请进入资源中心的 I1 工业图。"
        ]
      ],
      "video": "examples/so101/results/arm/SO101-装拆与联动.mp4",
      "links": [
        [
          "复盘建模与返修",
          "examples/so101/process/index.html",
          "图文攻略"
        ],
        [
          "自动拆装与联动",
          "examples/so101/results/arm/SO101-3D自动演示.html",
          "播放"
        ],
        [
          "两枚螺母怎样放",
          "examples/so101/results/arm/index.html#view=steps&role=follower&plate=A&step=F02",
          "工序 F02"
        ],
        [
          "拆下改进板",
          "examples/so101/results/mount/index.html",
          "外挂 004P"
        ],
        [
          "末端工业图",
          "examples/so101/results/industrial/离线看图.html#A04-02",
          "图模对照"
        ]
      ],
      "groups": {
        "图集与手册": [
          [
            "I1 末端工业图册",
            "examples/so101/results/industrial/SO101-工业图册-I1.pdf",
            "21 页 A3　PDF ↗"
          ],
          [
            "五套工业图与单件模型",
            "examples/so101/results/industrial/离线看图.html",
            "DWG / DXF / FCStd ↗"
          ],
          [
            "R1 全臂教学图册",
            "examples/so101/results/arm/SO101-工程图册.pdf",
            "96 页 A2　PDF ↗"
          ],
          [
            "装配与读图指南",
            "examples/so101/results/arm/manual/装配与读图指南.pdf",
            "40 页 A4　PDF ↗"
          ],
          [
            "装拆与联动短片",
            "examples/so101/results/arm/SO101-装拆与联动.mp4",
            "MP4 ↓"
          ]
        ],
        "模型与运动描述": [
          [
            "主臂总装",
            "examples/so101/results/models/leader.zip",
            "STEP · 14 MB ↓"
          ],
          [
            "从臂总装",
            "examples/so101/results/models/follower.zip",
            "STEP · 14 MB ↓"
          ],
          [
            "A、B 试装板与试片",
            "examples/so101/results/models/trial.zip",
            "STEP · 66 KB ↓"
          ],
          [
            "从臂带板试装总成 A / B",
            "examples/so101/results/models/fit.zip",
            "STEP · 28 MB ↓"
          ],
          [
            "四套运动描述与配套网格",
            "examples/so101/results/models/urdf.zip",
            "URDF · 7.3 MB ↓"
          ]
        ]
      },
      "guides": [
        {
          "title": "两颗螺母与主从臂装配",
          "source": "examples/so101/process/README.md",
          "page": "examples/so101/process/index.html"
        }
      ]
    },
    {
      "id": "dh16",
      "workflow": "hand",
      "name": "DH16 五指灵巧手",
      "version": "DH16  /  R2 + R1",
      "page": "hand.html",
      "viewer": "examples/dh16/v2/index.html",
      "cover": "examples/dh16/v2/cover.jpg",
      "publish": [
        "examples/dh16/index.html",
        "examples/dh16/LICENSE",
        "examples/dh16/v2",
        "examples/dh16/sample",
        "examples/dh16/NOTICE.md"
      ],
      "summary": "观察六路手背驱动如何分配给五指，切换到基础版比较结构。",
      "note": "R2 演示六路驱动和示意腱绳。候选机组按目录外形建模，轴端承载、线束和带载抓握仍待实测。R1 保留无驱动的结构基线。",
      "modes": [
        [
          "R2 六路手背驱动",
          "examples/dh16/v2/index.html",
          "从手背观察机组，选择手势或追踪单路传动。"
        ],
        [
          "R1 五指结构",
          "examples/dh16/sample/output/index.html",
          "观察掌架、销轴和五指的运动关系。R1 没有电机。"
        ]
      ],
      "video": "examples/dh16/v2/demo.mp4",
      "links": [
        [
          "看同轴模组装入食指",
          "joint.html",
          "J1 案例"
        ],
        [
          "食指改参复盘",
          "examples/dh16/sample/guide.html",
          "R1 图文"
        ],
        [
          "机组外形与安装接口",
          "examples/dh16/v2/drive.pdf",
          "R2 图册"
        ],
        [
          "复查六路传动",
          "examples/dh16/v2/drive-check.json",
          "检查记录"
        ],
        [
          "阅读驱动设计说明",
          "examples/dh16/v2/guide.html",
          "图文攻略"
        ]
      ],
      "groups": {
        "R2 · 六路驱动": [
          [
            "整手总装",
            "examples/dh16/v2/DH16-R2.step",
            "STEP"
          ],
          [
            "驱动图册",
            "examples/dh16/v2/drive.pdf",
            "PDF"
          ],
          [
            "接口图",
            "examples/dh16/v2/interfaces.dxf",
            "DXF"
          ],
          [
            "机组与零件清单",
            "examples/dh16/v2/BOM.csv",
            "CSV"
          ],
          [
            "运动描述与网格",
            "examples/dh16/v2/robot.zip",
            "URDF · ZIP"
          ],
          [
            "驱动演示",
            "examples/dh16/v2/demo.mp4",
            "MP4"
          ],
          [
            "姿态检查",
            "examples/dh16/v2/pose-check.json",
            "JSON"
          ],
          [
            "综合核验",
            "examples/dh16/v2/audit.json",
            "JSON"
          ]
        ],
        "R1 · 五指结构": [
          [
            "完整 CAD 包",
            "examples/dh16/sample/cad.zip",
            "ZIP"
          ],
          [
            "基础总装",
            "examples/dh16/sample/output/hand.step",
            "STEP"
          ],
          [
            "可编辑源文件",
            "examples/dh16/sample/output/hand.FCStd",
            "FreeCAD"
          ],
          [
            "零件图册",
            "examples/dh16/sample/output/atlas.pdf",
            "PDF"
          ],
          [
            "运动描述与网格",
            "examples/dh16/sample/robot.zip",
            "URDF · ZIP"
          ],
          [
            "五指演示",
            "examples/dh16/sample/output/demo.mp4",
            "MP4"
          ],
          [
            "建模参数",
            "examples/dh16/sample/right.json",
            "JSON"
          ],
          [
            "图册复核",
            "examples/dh16/sample/drawing-review.json",
            "JSON"
          ]
        ]
      },
      "guides": [
        {
          "title": "食指加长，指尖为什么离得更远了？",
          "source": "examples/dh16/sample/README.md",
          "page": "examples/dh16/sample/guide.html"
        },
        {
          "title": "六路驱动的选型与载荷路径",
          "source": "examples/dh16/v2/engineering.md",
          "page": "examples/dh16/v2/guide.html"
        }
      ],
      "reviews": [
        {
          "report": "examples/dh16/sample/drawing-review.json",
          "base": "examples/dh16/sample/output",
          "count": 62
        },
        {
          "report": "examples/dh16/sample/skill-review.json",
          "base": "examples/dh16/sample/output",
          "count": 3,
          "field": "original_sha256"
        }
      ]
    },
    {
      "id": "j1",
      "workflow": "hand",
      "name": "J1 同轴关节模组",
      "version": "DH16  /  J1",
      "page": "joint.html",
      "viewer": "examples/dh16/j1/index.html#hand",
      "cover": "examples/dh16/j1/cover.jpg",
      "publish": [
        "examples/dh16/j1/BOM.csv",
        "examples/dh16/j1/DH16-J1.step",
        "examples/dh16/j1/J1-interface.dxf",
        "examples/dh16/j1/J1-interface.pdf",
        "examples/dh16/j1/J1-module.step",
        "examples/dh16/j1/J1-robot.zip",
        "examples/dh16/j1/J1.mp4",
        "examples/dh16/j1/LICENSE",
        "examples/dh16/j1/README.md",
        "examples/dh16/j1/cad-check.json",
        "examples/dh16/j1/cover.jpg",
        "examples/dh16/j1/gear-check.json",
        "examples/dh16/j1/index.html",
        "examples/dh16/j1/mount-check.json",
        "examples/dh16/j1/parameters-example.json",
        "examples/dh16/j1/parameters.json",
        "examples/dh16/j1/parts.json",
        "examples/dh16/j1/review.json",
        "examples/dh16/j1/robot-check.json",
        "examples/dh16/j1/stack-check.json",
        "examples/dh16/j1/guide.html",
        "examples/dh16/j1/ref/kinematics.json",
        "examples/dh16/j1/ref/P00.step",
        "examples/dh16/j1/ref/F39.step"
      ],
      "summary": "看整手里的食指屈伸，同步观察电机、行星轮与输出法兰。",
      "note": "J1 是独立的原创改装样件，只驱动食指掌指关节。采用单级行星减速，名义减速比 4∶1。其余手指用作位置参照。",
      "modes": [
        [
          "整手屈伸",
          "examples/dh16/j1/index.html#hand",
          "看食指根部转动，对照同步剖视中的电机和输出法兰。"
        ],
        [
          "电机剖视",
          "examples/dh16/j1/index.html#section",
          "查看定子、转子、轴承和齿轮在同一轴线上的位置。"
        ],
        [
          "齿轮传动",
          "examples/dh16/j1/index.html#gear",
          "暂停后调到输出 30°，对照太阳轮的 120° 输入。"
        ],
        [
          "模组分解",
          "examples/dh16/j1/index.html#explode",
          "按组展开 51 个实体，检查支承和传动次序。"
        ],
        [
          "装入手掌",
          "examples/dh16/j1/index.html#install",
          "沿安装方向观察支架、模组和近节的配合。"
        ]
      ],
      "video": "examples/dh16/j1/J1.mp4",
      "links": [
        [
          "对照六路手背驱动",
          "hand.html",
          "R2 案例"
        ],
        [
          "固定端与输出端",
          "examples/dh16/j1/J1-interface.pdf",
          "接口图"
        ],
        [
          "复查安装空间",
          "examples/dh16/j1/mount-check.json",
          "检查记录"
        ],
        [
          "核对齿轮传动",
          "examples/dh16/j1/gear-check.json",
          "检查记录"
        ],
        [
          "阅读设计说明",
          "examples/dh16/j1/guide.html",
          "图文攻略"
        ]
      ],
      "groups": {
        "模组与整手": [
          [
            "模组总成",
            "examples/dh16/j1/J1-module.step",
            "STEP"
          ],
          [
            "装入整手",
            "examples/dh16/j1/DH16-J1.step",
            "STEP"
          ],
          [
            "安装接口图",
            "examples/dh16/j1/J1-interface.pdf",
            "PDF"
          ],
          [
            "编辑接口图",
            "examples/dh16/j1/J1-interface.dxf",
            "DXF"
          ],
          [
            "实例清单",
            "examples/dh16/j1/BOM.csv",
            "CSV"
          ],
          [
            "运动描述与网格",
            "examples/dh16/j1/J1-robot.zip",
            "URDF · ZIP"
          ],
          [
            "模组演示",
            "examples/dh16/j1/J1.mp4",
            "MP4"
          ]
        ],
        "参数与验证": [
          [
            "样件参数",
            "examples/dh16/j1/parameters.json",
            "JSON"
          ],
          [
            "替换参数示例",
            "examples/dh16/j1/parameters-example.json",
            "JSON"
          ],
          [
            "CAD 读回",
            "examples/dh16/j1/cad-check.json",
            "JSON"
          ],
          [
            "安装路径",
            "examples/dh16/j1/mount-check.json",
            "JSON"
          ],
          [
            "轴向尺寸链",
            "examples/dh16/j1/stack-check.json",
            "JSON"
          ],
          [
            "齿轮相位",
            "examples/dh16/j1/gear-check.json",
            "JSON"
          ],
          [
            "运动描述",
            "examples/dh16/j1/robot-check.json",
            "JSON"
          ]
        ]
      },
      "guides": [
        {
          "title": "从电机转子到指根输出",
          "source": "examples/dh16/j1/README.md",
          "page": "examples/dh16/j1/guide.html"
        }
      ],
      "reviews": [
        {
          "report": "examples/dh16/j1/review.json",
          "base": "examples/dh16/j1",
          "count": 15
        }
      ]
    },
    {
      "id": "rp1",
      "name": "RP1 人形机器人",
      "version": "RP1.3.4　/　28 DOF",
      "workflow": "robot",
      "page": "robot.html",
      "summary": "拆开 29 个连杆，观察步态和双臂插轴，再进入腕部、工位与 140 页分件图册。",
      "note": "整机默认使用自绘示意外观，可在工作台中载入上游 33 份 STL。轨迹只用于运动学讲解。",
      "viewer": "examples/rp1/body/web/index.html#pose",
      "cover": "examples/rp1/body/web/cover.jpg",
      "modes": [
        [
          "整机关节",
          "examples/rp1/body/web/index.html#pose",
          "点选连杆并调节角度。完整外观可通过下方“载入上游外观”读取，或从本机选取原版 meshes 目录。"
        ],
        [
          "分级拆装",
          "examples/rp1/body/web/index.html#explode",
          "按双臂、腰腿、各肢段展开。点“反向”可复装。"
        ],
        [
          "双足步态",
          "examples/rp1/body/web/index.html#walk",
          "观察两脚交替抬高与膝关节变化，未验证动态平衡。"
        ],
        [
          "双臂插轴",
          "examples/rp1/body/web/index.html#work",
          "点“局部”观察左侧扶套、右侧对孔与插轴。"
        ],
        [
          "自动导览",
          "examples/rp1/body/web/index.html#tour",
          "36 秒连续演示整机、连杆展开、步态和插轴。"
        ]
      ],
      "links": [
        [
          "从整机到分件",
          "examples/rp1/whole.html",
          "工作流与资料边界"
        ],
        [
          "单机用量与待核项",
          "examples/rp1/factory/web/index.html",
          "142 个料号"
        ],
        [
          "原机分件参考图",
          "examples/rp1/factory/web/RP1-28DOF.pdf",
          "PDF · 140 页"
        ],
        [
          "腕端干涉与改进",
          "examples/rp1/guide.html",
          "R42 · 实战"
        ],
        [
          "从传动到定位",
          "examples/rp1/labs/web/index.html",
          "G9 / I1 / CELL"
        ]
      ],
      "groups": {
        "整机 · 连杆与动作": [
          [
            "零位示意模型",
            "examples/rp1/body/web/RP1-schematic.glb",
            "GLB"
          ],
          [
            "整机零位三视图",
            "examples/rp1/body/web/views.pdf",
            "示意 PDF"
          ],
          [
            "整机运动导览",
            "examples/rp1/body/web/RP1.mp4",
            "MP4"
          ],
          [
            "运动链与限位",
            "examples/rp1/body/web/data/links.csv",
            "CSV"
          ],
          [
            "双足步态",
            "examples/rp1/body/web/data/walk.csv",
            "CSV"
          ],
          [
            "双臂插轴",
            "examples/rp1/body/web/data/work.csv",
            "CSV"
          ]
        ],
        "制造资料 · 历史归档": [
          [
            "原机分件索引",
            "examples/rp1/factory/web/index.html",
            "142 个料号"
          ],
          [
            "原机分件图册",
            "examples/rp1/factory/web/RP1-28DOF.pdf",
            "140 页"
          ],
          [
            "加工清单",
            "examples/rp1/factory/web/parts.csv",
            "CSV"
          ],
          [
            "待核项",
            "examples/rp1/factory/web/held.csv",
            "24 项"
          ],
          [
            "配置物料表摘录",
            "examples/rp1/body/web/data/BOM.csv",
            "460 行"
          ],
          [
            "原厂实体与源装配",
            "https://github.com/Roboparty/RP1_hardware/releases/tag/v0.1.1",
            "上游 ↗"
          ]
        ],
        "机构实战 · 历史设计": [
          [
            "三件定位工位",
            "examples/rp1/labs/web/station/interactive.html",
            "I1"
          ],
          [
            "两级齿轮传动",
            "examples/rp1/labs/web/G9/index.html",
            "G9"
          ],
          [
            "双臂夹具与工位",
            "examples/rp1/labs/web/CELL/index.html",
            "CELL"
          ],
          [
            "图册与试形件",
            "examples/rp1/labs/web/index.html",
            "四组资源"
          ]
        ],
        "R42 · 离线复建与追溯": [
          [
            "腕部复建包 · 含源码",
            "examples/rp1/RP1-R42.zip",
            "ZIP"
          ],
          [
            "工程包校验值",
            "examples/rp1/RP1-R42.zip.sha256",
            "SHA-256"
          ],
          [
            "来源与改动",
            "examples/rp1/NOTICE.md",
            "MD"
          ],
          [
            "原始件出处",
            "examples/rp1/source/origin.json",
            "JSON"
          ]
        ],
        "R42 · 样件与清单": [
          [
            "装配模型",
            "examples/rp1/sample/R42.step",
            "STEP"
          ],
          [
            "盖板试形",
            "examples/rp1/sample/A03.stl",
            "STL"
          ],
          [
            "实例清单",
            "examples/rp1/sample/BOM.csv",
            "CSV"
          ],
          [
            "工程图册",
            "examples/rp1/sample/R42.pdf",
            "PDF"
          ]
        ],
        "R42 · 可编辑图纸": [
          [
            "R42 · 总装",
            "examples/rp1/sample/R42.dxf",
            "DXF"
          ],
          [
            "A03 · 沉座盖板",
            "examples/rp1/sample/A03.dxf",
            "DXF"
          ],
          [
            "A01 · 槽盘",
            "examples/rp1/sample/A01.dxf",
            "DXF"
          ],
          [
            "T01 · 工具盘",
            "examples/rp1/sample/T01.dxf",
            "DXF"
          ],
          [
            "A10 · 支承套",
            "examples/rp1/sample/A10.dxf",
            "DXF"
          ],
          [
            "T10 · 锁销",
            "examples/rp1/sample/T10.dxf",
            "DXF"
          ]
        ],
        "R42 · 验证记录": [
          [
            "本版评审",
            "examples/rp1/validation/review.json",
            "JSON"
          ],
          [
            "改深试验",
            "examples/rp1/validation/variation.json",
            "JSON"
          ],
          [
            "解压复做",
            "examples/rp1/validation/replay.json",
            "JSON"
          ],
          [
            "本机环境",
            "examples/rp1/validation/environment.json",
            "JSON"
          ],
          [
            "文件摘要",
            "examples/rp1/validation/snapshot.json",
            "JSON"
          ]
        ]
      },
      "publish": [
        "examples/rp1/images",
        "examples/rp1/sample",
        "examples/rp1/validation",
        "examples/rp1/guide.html",
        "examples/rp1/guide.md",
        "examples/rp1/NOTICE.md",
        "examples/rp1/RP1-R42.zip",
        "examples/rp1/RP1-R42.zip.sha256",
        "examples/rp1/source/LICENSE",
        "examples/rp1/source/LICENSES.md",
        "examples/rp1/source/origin.json",
        "examples/rp1/body/web",
        "examples/rp1/labs/web",
        "examples/rp1/factory/web",
        "examples/rp1/whole.html",
        "examples/rp1/whole.md"
      ],
      "guides": [
        {
          "title": "整机到分件的五步工作流",
          "source": "examples/rp1/whole.md",
          "page": "examples/rp1/whole.html"
        },
        {
          "title": "一颗螺钉为什么会挡住换手？",
          "source": "examples/rp1/guide.md",
          "page": "examples/rp1/guide.html"
        }
      ],
      "reviews": [
        {
          "report": "examples/rp1/sample/checks.json",
          "field": "outputs",
          "base": "examples/rp1/sample",
          "count": 33,
          "approval": "examples/rp1/validation/review.json",
          "seal": "examples/rp1/validation/snapshot.json"
        }
      ],
      "video": "examples/rp1/body/web/RP1.mp4",
      "related": [
        [
          "实战讲解",
          "examples/rp1/whole.html"
        ],
        [
          "原机分件库",
          "examples/rp1/factory/web/index.html"
        ],
        [
          "腕部快换",
          "examples/rp1/sample/index.html"
        ],
        [
          "精密插轴",
          "examples/rp1/labs/web/station/interactive.html"
        ],
        [
          "两级传动",
          "examples/rp1/labs/web/G9/index.html"
        ],
        [
          "双臂工位",
          "examples/rp1/labs/web/CELL/index.html"
        ]
      ]
    }
  ]
}
