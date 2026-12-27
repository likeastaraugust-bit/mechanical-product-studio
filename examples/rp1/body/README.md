# RP1 整机展示的重建与复核

[整机工作台](web/index.html) · [五步案例](../whole.md) · [腕部独立复建](../README.md) · [来源与边界](../NOTICE.md)

## 如何复用

静态站点直接使用封存的 web 目录。用 Python 3.12 安装项目整机技能的依赖和浏览器即可在新副本中重建展示。以下命令从仓库根执行。重新导出时需核对资产差异并更新站点，不要改动历史来源。

~~~sh
python -m pip install -r .agents/skills/humanoid-robot-studio/scripts/requirements.txt
python -m playwright install chromium
python -B examples/rp1/body/tools/build.py
python -B examples/rp1/body/tools/media.py
python -B examples/rp1/body/tools/media.py video
python -B examples/rp1/body/tools/check.py
python3 -B site/build.py --check
~~~

- data/model.json 存 29 个连杆的关节读数及原版外观的参考包络。坐标为毫米，关节角用弧度。GLB 使用米，项目 X、Y、Z 依次对应 GLB 的 Z、X、Y。展示模型的外壳是依据关节位置独立绘制的示意，不能用于测量实际外廓。
- data/motion.json 存既有工作室的两段运动采样。前 28 列为关节角，其后为骨盆平移、工件高度偏移和夹具动作。观察空间、夹具、接触和插装过程均为教学设定。工具偏移和初始姿态需在不同平台重新建立。CSV 用于检查时间、轴序和读数。
- tools/station.json 仅存项目自制的三件工装显示数据，对应 [I1 工位](../labs/web/station/interactive.html)。视图中的三维拆装按连杆展开，制造料号清单另查 [历史索引](../factory/web/index.html)。
- web/data/visuals.json 记录 33 份原始外观的相对文件名、分组、长度与 SHA-256。网页默认完全离线。点按钮后浏览器从固定上游读取原始 STL。可改用本机同版 meshes 文件夹，无需上传。原版外观仅在全部通过校验后替换，失效时保留自绘装配。网页不提供原网格下载包。
- 工程边界分别记录。R42 V4 是独立评审的局部样件，腕部包中的技能是当时的快照。原机加工图、G9、I1、CELL 采用历史资产。仓库的技能入口和维护流程持续更新。完整站点从 site/catalog.json 生成。上游 CAD、历史原始档案以及未确认再分发依据的运动模型另行保存。
