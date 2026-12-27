# 给 Mechanical Product Studio 增加工作流与案例

**工作流回答“怎样做”，案例回答“做出了什么”。** 顶部导航只放首页、工作流、案例库、资源中心。新产品先归入既有技能。只有资料类型、专用建模和验收方式出现稳定差异，才新增一条工作流。

| 遇到的任务 | 放在哪一层 | 示例 |
|---|---|---|
| 同一产品的迭代 | 原案例的版本或视图 | DH16 R1、六路手背驱动 R2 |
| 同一工作流下独立的方案，有自己的模型、记录和操作台 | 新案例 | J1 同轴关节用单独的接口与验证记录，和 R2 分开 |
| 新类别需要不同的输入、建模规则和核验方法 | 新 Skill 与代表案例 | 机械臂、灵巧手、人形机器人各自独立 |
| 跨工作流的集成项目 | 各自保留来源，在总装案例标明主工作流、版本和接口 | 腕部装手时分别保留臂端法兰、手端安装板、坐标变换和活动空间检查 |

## 文件分工

~~~text
.agents/skills/
  mechanical-product-studio/   机械臂与配件，保留原调用名
  dexterous-hand-studio/       灵巧手与关节模组
  humanoid-robot-studio/       整机、运动与跨系统装配
examples/
  rp1/                         腕部快换、参数源文件、离线复建包、验证记录
  so101/                       图文过程、主从臂、试装板、图册与证据
  dh16/
    sample/                    R1 被动铰接、改参过程、基础整手与图纸
    v2/                        R2 六路手背驱动与检查记录
    j1/                        食指同轴模组、装手样件、源代码和基准件
    tools/                     此产品专用的 R2 构建工具
site/
  catalog.json                 工作流、案例、资源、文章及发布范围
  files.json                   技能文件用途和参与步骤
  generate.py                  由目录生成页面、导航及离线数据
  build.py / checks.py         攻略转换、打包与校验
  stats.py                     SO-101 证据复算
  app.js / design.css          离线交互和统一视觉样式
docs/                          项目维护说明
runs/                          本地工作批次，排除出 Git 和静态站点
_site/                         可部署的静态成品，由构建器生成
~~~

每个 Skill 保留自己的入口、运行说明、模板及脚本。[共用文件登记表](../site/shared.json) 指定每个文件的维护来源、使用技能和上次同步的 SHA-256。原有 13 项与投影、质量检查由机械臂维护。灵巧手向整机技能额外提供 sheets.py。专用代码和零件数据独立维护。只复制灵巧手技能即可重建基础 R1，R2 和 J1 需要对应案例中的脚本和基准件。

## 共用文件如何升级

只改登记的维护来源。执行下列命令预览后同步到各独立目录。使用方出现独立修改时保留现场、停止整次写入，人工核对两版后再同步。若是有意分叉，先明确归属并更新登记。站点生成只检查登记表，不能覆盖技能文件。修改依赖时各自核实 requirements.txt。

~~~sh
python3 -B site/sync_skills.py
python3 -B site/sync_skills.py --apply
python3 -B site/sync_skills.py --check
# 以下两项使用已装 CAD 和浏览器依赖的 Python 3.12
python -B site/test_skills.py
python -B .agents/skills/humanoid-robot-studio/scripts/robot_input_test.py
~~~

回归包括非对称倒角的左视、解析外廓与标注、多根 STEP、左右同名网格、混合轴运动、冲突证据和同步保护。新增样件应独立封存和审阅。RP1 的维护入口为 [复建说明](../examples/rp1/README.md)。有封存与有效评审后，运行 `python examples/rp1/pack.py 批次路径 新包.zip`，核对解压后复建与改参结果。网页的 sample、validation 和对应的工程包需来自同一版。不得把私有批次直接放入站点。

## 新增一个产品案例

1. 在 `examples/<产品代号>/` 放已选定的样件。把可公开下载的文件、重建脚本和本地工作文件分开，记录版本、来源、许可、假设和已验证范围。保留发布过的旧链接。
2. 在 [site/catalog.json](../site/catalog.json) 的 `cases` 中复制一个相近条目。使用唯一的 `id`，让 `workflow` 指向工作流 ID。填写 `name`、`version`、`summary`、`note`。首页展示清单前 4 项，其余可在案例库筛选。
3. `page` 是根目录的专题页名。指定 `cover`、`viewer`、`video` 和 `modes`。只有交互演示时用 `still` 指定讲解图片，省去 `video`。每个模式按 “名称、相对网址、操作提示” 填写，首项与默认工作台一致。新工作台若使用自定义 URL 锚点，需要在 [checks.py](../site/checks.py) 为它声明有效取值，并测试直接打开和视图切换。
4. 在 `links` 中列出“标题、网址、类别”，在 `groups` 中按版本或用途分组列出“下载名、路径、格式”。资料入口由清单统一生成，资源页的锚点就是案例 ID。
5. 可选的 `guides` 项包含 `title`、`source`、`page`。新攻略使用同一目录下的 Markdown 源文件和 `guide.html`，相对链接以原文目录为基准。转换器支持二级标题、图片、表格、列表、引用和围栏代码块。复杂 Markdown 请先检查渲染效果。
6. 只在 `publish` 中列出要发送到 Pages 的文件，路径从 `examples/` 开始。列入整个目录会递归发布，含源代码或私有文件的目录应逐个指定。生成的攻略、插图、基准件、网格、下载和许可也要包含在内。注意 GitHub 公开仓库本身同样可以下载，私有资料请留在仓库外或本地批次。
7. 有文件摘要时，用 `reviews` 登记审阅记录 `report`、被审文件根目录 `base`、哈希表键名 `field`（默认 sha256）和应有数量 `count`。改版应重新审阅并更新记录。文件摘要一致只表示对应文件未变。

## 新增一条工作流

1. 在 `.agents/skills/<技能名>/` 新建独立 Skill。将可复用的选品、制作及核验规则写入该目录，按需提供 `agents/`、`assets/`、`references/`、`scripts/`。在入口说明与相邻技能的任务边界。
2. 在 `workflows` 加一项。填写独立的 `id`、与文件夹及 SKILL.md 中 name 一致的 `skill`，以及 `name`、`tag`、`summary`、`focus` 和 `prompt`。在 `stages` 依次描述选品、建模、拆装、出图和评审。每步依次填写标题、输入、操作、产物、决定或限制、图片路径、图注。
3. 在 [site/files.json](../site/files.json) 登记新增文件。键为技能内相对路径，值为用途短名、说明、参与步骤编号串。例如 “25” 代表建模和评审。通用文件可以复用已有说明。若不同技能的同名文件用途不同，使用独立路径。
4. 至少准备一个能代表新流程的完整总成，验证技能可独立调用，并按上文登记案例。无需改动顶部导航。

## 构建与检查

在仓库根目录运行。构建站点只需标准库。根目录的 HTML、攻略 HTML 和 `site/catalog.js` 都由源码生成，修改模板和清单后再构建。

~~~sh
python3 -B site/build.py --check
python3 -B site/build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
~~~

- `--check` 重建源页面并校验临时包，保留已有 `_site/`。常规构建通过后替换构建器创建的 `_site/`。不要把手工文件放进去。
- 用文件方式和网站子目录各打开一遍，确认技能切换、文件和步骤关联、案例筛选、三维视图切换、移动端按需加载、视频、图册及资源锚点。工作台需要支持 WebGL 2 的浏览器。
- 保持 [原 SO-101 入口](../studio.html) 可以直达。R2 六路驱动和 J1 单轴驱动分别使用 [hand.html](../hand.html) 和 [joint.html](../joint.html)。J1 默认显示整手与同步电机剖面。
- 检查每个新增文件的来源和发布范围。保留 LICENSE、NOTICE 和第三方声明。核对 Git 状态后再决定提交和上传。Pages 仍由维护者手动触发，网页只部署 `_site/`。
