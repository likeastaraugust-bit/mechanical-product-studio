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
    }
  ]
}
