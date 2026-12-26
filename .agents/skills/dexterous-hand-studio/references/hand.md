# DH16 右手样件的专用路线

使用 Python 3.12 和 scripts/requirements.txt。安装后确认 Playwright 可启动 Chrome 或 Chromium。命令从仓库根运行，给每次变体指定新的目录。分发 Skill 时连同 assets、scripts、references、agents 和许可一起保留，内置的 [R1 参数](../assets/right.json)与[示例参数](../../../../examples/dh16/sample/right.json)一致。若单独安装，将 S 设为实际的 scripts 目录，P 设为已安装依赖的解释器。改参时先将文件复制到独立批次，在副本上修改并将 C 指向副本。

~~~sh
S=.agents/skills/dexterous-hand-studio/scripts
P=.venv/bin/python
C=examples/dh16/sample/right.json
if [ ! -f "$C" ]; then C="$S/../assets/right.json"; fi
O=work/dh16-right-01
"$P" "$S/hand.py" "$C" "$O"
"$P" "$S/check_hand.py" "$C" "$O" 12
"$P" "$S/atlas.py" "$C" "$O"
"$P" "$S/film.py" "$O"
~~~

- hand.py 生成 STEP 总装和零件、BOM、STL、URDF、关节表及交互页。需要 FCStd 时给 hand.py 加上 `--freecad`，按 run.md 与 production.md 准备环境。FCStd 保留分件实体，特征参数在 JSON 和 Python 中。
- 图册使用独立的 PDF 和 DXF。可选 --dwg 调用适用于 Apple Silicon Mac 的转换工具。未生成的格式不可声称已交付，发布前清理页面中对应下载入口。电影由浏览器逐帧渲染。
- fingers 每行按代码、指名、指根 X 坐标、各段长度填写。顺序 L/R/M/I/T 指小指、无名指、中指、食指、拇指。四根长指各三段，拇指四段。各段取 21 至 52 的整数毫米，末节量至指尖，其余为轴距。当前掌架孔型固定。pin 与 hole 是全手统一的直径，试配前先以孔下限减轴上限检查最小间隙。改变孔径需同步校核壁厚、外形和配合。
- poses 包含 open、curl、pinch、point。每组角度单位为度，从根到尖按上面的手指顺序排列。各轴限位 0 到 90 度仅用于演示。零位局部 +Y 指向远端，绕局部 X 正向屈曲。拇指根绕 Z 转 -90 度，之后两次绕局部 Y 分别转 -90 和 +90 度。URDF 转为米和弧度，网格使用毫米缩放。effort 与 velocity 为零占位，不连接实机。
- check_hand 读取分件 STEP，比较 URDF 正向运动学与 CAD 变换，在零位和每条从零位到手势的等角插值路径抽样。先用包围盒排除分离对，再用实体求交，按相对变换复用结果。报告记录超过 0.0001 立方毫米的体积相交，单列食指与拇指末段的最短距离。修正 JSON 或几何后重建整套文件。抽样不能证明连续运动安全，装拆动画为层级示意。
- 检查分件总数、ID、姿势、坐标与 4 类图纸入口。换长度后图号可能变化，勿把旧目录中的图册一起打包。发布使用的样件要排除临时文件、源路径和个人信息。
