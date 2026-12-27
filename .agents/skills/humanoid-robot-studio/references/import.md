# 整机输入与迁移测试

## 只复制整机技能

使用 Python 3.12，安装本技能 `scripts/requirements.txt` 和浏览器。确认系统有中文字体。下列命令从单独复制的技能目录运行，输出目录须为新路径。

```sh
python -m pip install -r scripts/requirements.txt
python -m playwright install chromium
python scripts/robot_input.py practice --out ../hinge-40
python scripts/robot_input.py practice --length-mm 52 --out ../hinge-52
python scripts/robot_input_test.py
```

摇臂两孔中心距默认 40 mm，可调范围 24 至 80 mm。两版的轴径均为 8 mm，孔径 8.2 mm。增大孔距后，摇臂全长从 56 mm 变为 68 mm，零位末端的 X 从 40 mm 变为 52 mm，转到 +90° 后的 Y 同步增加 12 mm。模型参数和运动限值均为教学设计。

- 在各批次的 `out/P001/HINGE/` 中离线打开 `interactive.html`，沿 +Z 拆下摇臂，再反向复装。打开 `motion.html` 观察绕轴转动和零位。可对照装配 STEP、单件 PDF、DXF、物料表、URDF、网格与报告。
- `source/P001/HINGE/` 含单件实体、轨迹、参数及输入盘点。检查 `inventory.json` 的末端坐标和 `overlap_mm3.json` 的实体交集。旋转每 15° 抽查一次，提离每 2 mm 抽查一次。未覆盖连续碰撞、防脱、承载、工艺与实机验证。
- 参数化源码位于 `scripts/robot_input_practice.py`，模板位于 `assets/practice/`。命令使用本技能的 `flow.py` 从名录导入执行至 `seal`，只封存自检结果。独立复核与后续批量批准另行办理。

## 导入新资料

```sh
python scripts/robot_input.py inspect ../robot --out ../inventory
python scripts/robot_input.py inspect ../robot --urdf urdf/model.urdf --trajectory motion.csv --out ../motion
python scripts/robot_input.py inspect ../hinge-52/source/P001/HINGE --urdf hinge.urdf --trajectory trace.csv --out ../trace-52
```

输出的 `inventory.json` 记录相对文件名、字节数和 SHA-256。CSV、TSV、Excel 保留原字段及行号，Excel 使用工作表名与行号、公式缓存值。源表需要首行单层表头。专用适配按料号、版次和配置对齐各表，数量单位与冲突证据分别记录。STEP/STP 按导入后的 mm 单位读取实体数、面数、外廓、体积和有效性，`valid=false` 需另查原因，不得用于无条件出图。无闭合实体的布局留作参考。原生 CAD、图片、网页存档、PDF 和独立网格保留索引，原文件留在输入目录。提取参数时另附原页、网址、型号、版次、证据类别及使用条件。对明确为 mm 的打印网格，可运行 `python scripts/quality.py part.stl` 另查网格，切片和异常相交需进一步检查。

- URDF 和轨迹路径均相对资料根目录。网格及纹理相对 URDF，允许在根内用 `../meshes/`，同名文件保留各自路径。`package://pkg/mesh.obj` 映射至资料根下 `pkg/mesh.obj`。拒绝外部路径、绝对路径、软链接和未解析引用。进入 `flow` 打包前将包名引用在副本中改成相对路径，按原目录列入 `prepared.urdf`。不解析 OBJ 或 DAE 内的间接引用。
- 支持单根树的 fixed、revolute、continuous、prismatic。拒绝重复关节、多父、断链、非单位轴和 mimic。按父子关系遍历，同层保留声明次序。缺省轴采用 +X，缺省原点和姿态为零。URDF 位移与旋转采用米和弧度。工具偏移可用固定末端关节给出。检查 `zero_transform_m` 和有界关节的 `zero_in_range`。若零位越限，需补充有效初始姿态。
- 轨迹可省略。UTF-8 CSV 表头为 `time_s` 及全部可动关节名，列顺序不限。时间非负且严格递增，各关节用弧度或米。检查位置限位和已给定的速度上限，连续旋转关节须使用展开角。按分段线性插值核算相邻点速度，`samples[].tips_mm` 为每个叶节点的毫米坐标。未检动力学与连续避碰。

## Duke Humanoid V2 局部测试

在含案例的仓库根执行。技能本身无需这些测试资料。

```sh
python examples/rp1/tests/duke.py --skill .agents/skills/humanoid-robot-studio \
  --inputs runs/robot/01-selection/evidence/inputs --out runs/robot/staging/duke-check
```

输入目录包含 `cad-files.csv`、`printed-parts.csv`、`cnc-parts.csv` 以及清单中的 rev01 踝罩 A 和踝滚转输出轴 STEP、踝罩 STL。支持清单相对目录和同名平铺文件。仅核对这两个料号、单机用量、原件摘要、实体有效性、护罩网格与两份 A3 参考图。原方向的隐藏线投影出现轮廓偏差，图纸先减去实体包围盒中心，再绕 X 正转 15° 或 90°。准确变换见 `duke.json`。未确认护罩上下对应关系和制造条件。测试不复制上游原件到成果目录。
