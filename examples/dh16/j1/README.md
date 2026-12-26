# J1 ｜ 食指根部的同轴关节模组

这是 DH16 原创右手的单关节改装。只驱动食指掌指关节，保留近节的 39 mm 轴距。以 DH16 原被动销铰的中心 (33, 86, 0) 为新原点，正 X 为转轴。J1 独立于 R2 的手背绳驱方案。没有采用公司内部的图纸、零件或实测数据。

![J1 的动力、减速与输出部件](cover.jpg)

**快速查看**　解压整个文件夹，在 Chrome 或支持 WebGL 2 的浏览器打开 [index.html](index.html)，默认播放装入 J1 的整手屈伸。左边显示 92 件整手，右边显示同一时刻的电机剖面。仅食指根部单轴运动，演示范围 0°–75°，其余关节锁定。系统启用「减少动态效果」时点击播放即可。

拖动滑块、暂停或倒放，整手与剖面同步变化。在输出 30° 处暂停，转子应为 120°。点剖面小窗可放大，点「整手屈伸」返回。两个视角共用 CAD 网格与运动矩阵，小窗使用独立相机，沿轴向移开各组，改用剖切件并隐藏四个绕组，显示 47 件。组间距离只为观察留白。

页面支持离线查看。图纸、模型和影片使用相对路径。[原版 30 秒高清演示](J1.mp4) 保留分镜讲解，末段展示整手屈伸，本次双视图更新仅用于交互页面。

## 建议的观察顺序

1. **[整手屈伸](index.html#hand)**　绿色近节随法兰旋转，食指中节和末节保持伸直，邻指不动。0°–75° 是本版演示范围，未标定硬限位。
2. **[剖视](index.html#section)**　点「合壳」看 Ø18 × 19 mm 的外形。点「剖开」看分段移开的控制板、定子、转子、轴承、齿轮、行星架和输出法兰。
3. **[齿轮](index.html#gear)**　暂停后拖动至输出 30°。输入太阳轮转 120°，三颗行星轮中心一起公转 30°，每颗行星轮相对地面自转 −60°。亮点可追踪相位。齿数 18 / 18 / 54，模数 0.25 mm，齿圈固定。名义减速比为 1 + 54/18 = 4。参考 [KG Stock Gears 行星机构计算](https://www.kggear.co.jp/en/wp-content/themes/bizvektor-global-edition/pdf/9.9_Calculation-for-Planetary-gear-mechanism_TechnicalData_KGSTOCKGEARS.pdf)。
4. **[分解](index.html#explode)**　分组展开 51 个实体。点击任一可见件查看编号及运动归属。内部爆炸图表示部件层次。装配动作请看「装手」。
5. **[装手](index.html#install)**　耳板接入模组，装两侧锁件，整组横移到插座上方，送入掌架，再插入 Z1/Z2 两枚横销。倒放可看拆出路径。装拆均在零位开始。预装是因为中指挡住了固定侧锁件直推路径。尚未验证工具空间。

## 文件与依据

| 文件 | 用途 |
|---|---|
| [J1-module.step](J1-module.step) | 51 件同轴模组。固定端 X = −9.5，输出端 X = +9.5 |
| [DH16-J1.step](DH16-J1.step) | 92 件装手总成，已包含模组。P3 为改装掌架，FIXEAR 为固定耳座，IF3 为新近节 |
| [接口 PDF](J1-interface.pdf) · [接口 DXF](J1-interface.dxf) | A3 评审图和 1∶1 R2018 接口线图，9 个可编辑尺寸。锁件剖面看 PDF |
| [BOM](BOM.csv) · [参数](parameters.json) | 每个实例的名称、运动组和本版设计假设。材料与采购状态未定 |
| [J1-robot.zip](J1-robot.zip) | URDF 与米制 STL。只给 J_IF3 输入弧度角，播放器需支持 mimic。省略碰撞、惯性及实机控制 |
| [独立审阅](review.json) · [零位装配](stack-check.json) · [接口与拆装](mount-check.json) | 读回 CAD 并对照孔位。检查 4,186 对实体，未检出超过 0.000001 mm³ 的相交。动作按 5° 间隔采样，拆装为分段采样 |
| [齿面](gear-check.json) · [URDF](robot-check.json) | 一齿周期 73 个位置，URDF 16 个姿态。无负载的运动学检查 |

## 设计时修正的两处问题

- 线圈外角与铁芯干涉。绕组径向宽度从 2.02 收至 1.80 mm，最小名义缝隙约 0.06 mm。
- 固定支承座与转动法兰共面。把支承端从 X = 7.65 收至 7.53 mm，留出 0.12 mm。只检查体积穿透会漏掉这类端面接触。

**本版只供数字评审。** 轴承只表达支承区和内外圈，电子元件、磁靶、锁件和绕组按概念占位。锁件未定义牙型，两个横销尚无止退结构。未设计完整电路、线束、热路径、控制和机械限位。0.30 mm 是名义电机气隙。额定扭矩、输出刚度、回差、温升、寿命和手指负载均待验证。不能从传动比直接推断电机适用性或指尖力。

## 更换实物规格

优先提供脱敏外形或 STEP、固定端与输出端基准、定位止口、孔系与有效螺纹深度、输出轴线、线束出口、回转范围。若要校核承载，再补力矩–速度曲线、负载谱与允许温升。真实模组可能有不同的齿轮级数和轴承配置，必须重新布置超出当前结构的部分。

参数文件只在本版结构范围内有效。可联动改孔分布圆、耳孔、锁件、啮入深度、部分外径和气隙。两端面跨距 19 mm、齿数和轴系固定。参数超范围会停止生成，防止只改外观就放行。用下面命令在独立新目录重建两个 STEP 和 BOM，原样件不覆盖。图纸、装配检查和影片不会自动套用到变体。

~~~sh
python3 -B src/build.py --variant parameters-example.json work/variant
~~~

示例已试建并读回。两端分布圆由 Ø12 改到 Ø11.6，耳板孔 Ø1.7，锁杆 Ø1.30，进入深度 1.00 mm。转子半径由 4.35 改到 4.25 mm，名义气隙由 0.30 变为 0.40 mm。此例仅验证改参链路。

## 复核及重建

请先取得[完整仓库](https://github.com/likeastaraugust-bit/mechanical-product-studio)，在副本的 `examples/dh16/j1/` 下运行以下命令。重建需要仓库里的 `src/` 和 `ref/`，网站只提供演示、下载和核验所用的基准件。脚本按 Python 3.12 编写，使用 cadquery、numpy、scipy、trimesh、ezdxf、pypdf、reportlab、playwright、imageio-ffmpeg 和 Pillow。图纸脚本默认使用 macOS 华文黑体，浏览器优先使用 Chrome。ref 下的参考几何来自原项目 DH16，Three.js、fflate 的许可随包保留。

~~~sh
python3 -B src/review.py
python3 -B src/test.py
~~~

仅更新交互页面时，在副本中运行 `python3 -B src/build.py --page`。若无 `work/model.json`，脚本将复用随附 `index.html` 中的 CAD 网格，核对参数和零件表，再用 `src/layout.html`、`src/scene.js` 和 `src/movie.js` 重新生成页面。随后运行 `python3 -B src/test.py`，核对原文件哈希、双视图同步、五种模式的直达链接、播放控制、五档屏宽及原影片解码。

完整重建只在副本中进行。运行 src/planet.py、src/mount.py、src/check_stack.py，然后运行 src/build.py、src/robot.py、src/interface.py、src/movie.py。新文件需重新审阅。原审阅的分数和摘要只属于 review.json 列出的文件，不涉及交互页面和影片。

