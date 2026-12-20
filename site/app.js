const $ = selector => document.querySelector(selector)
const labels = ['选品','建模','拆装','出图','评审']
const directory = [
  ['SKILL.md','工作流入口','说明适用场景、资料优先级和每个阶段的操作顺序。规定什么时候要等你选范围，什么时候必须停下来等批量批准。','12345'],
  ['agents/openai.yaml','界面配置','设置 Codex 中显示的技能名称、简介和默认提问。','1'],
  ['references/run.md','运行说明','列出运行环境、名录格式和各阶段命令，说明如何从已有批次续作。','12345'],
  ['references/production.md','制作规则','定义资料等级、实例编号和装配要求，约定动画、模型与工程图的制作方法。','234'],
  ['references/review.md','评审规则','定义逐件评分、逐页检查、阻断条件以及返修后如何重新核验。','5'],
  ['scripts/flow.py','流程控制','导入名录、生成选择表、锁定样件范围，检查交付文件、评审状态与批量批准记录。','12345'],
  ['scripts/render.py','成果生成','读取已定位的 STEP 和装配清单，按勾选格式调用相应工具，汇总核验结果。','2345'],
  ['scripts/native.py','三维源文件','在 FreeCAD 中写入零件和依据，重新打开 FCStd 文件，检查实体数量、有效性和体积。','25'],
  ['scripts/media.py','交互与视频','准备显示网格与动作信息，生成离线拆装页面，调用浏览器检查效果并按需录制。','35'],
  ['scripts/projection.py','几何投影','计算正投影、可见线、隐藏线和剖切轮廓，为标注提供几何依据。','4'],
  ['scripts/sheets.py','参考图生成','把投影和尺寸放进图幅，生成 DXF 与 PDF 参考图。工程定义需要再按项目补齐。','4'],
  ['scripts/requirements.txt','运行依赖','记录 Python 依赖与版本范围，包括 Excel 读取、CAD 处理、浏览器和 PDF 核验工具。','12345'],
  ['scripts/dwg/adapter.py','DWG 适配','将 DXF 转为 2018 兼容的 DWG，再用独立读取工具检查转换结果。','45'],
  ['scripts/dwg/bootstrap.py','工具准备','在 Apple Silicon Mac 上准备指定版本的转换与读回工具，供后续批次复用。','45'],
  ['scripts/dwg/Bridge.csproj','转换项目','定义 .NET 桥接程序的编译配置和 CAD 库依赖。','4'],
  ['scripts/dwg/Program.cs','格式转换','用 ACadSharp 读入 DXF、检查格式与单位并写出 DWG。','4'],
  ['scripts/dwg/ACadSharp.LICENSE.txt','组件许可','保留 CAD 读写库 ACadSharp 的许可和版权信息。','4'],
  ['scripts/dwg/CSUtilities.LICENSE.txt','组件许可','保留桥接程序依赖 CSUtilities 的许可和版权信息。','4'],
  ['assets/choose.html','选择表模板','展示推荐理由、待核项和预计工作量。选择总成、指定一个样件并勾选交付格式。','1'],
  ['assets/studio.html','拆装模板','承载三维画面、零件列表与拆装步骤。每个项目填入自己的几何和运动数据。','3'],
  ['assets/vendor.min.js','离线依赖','为拆装模板提供本地三维渲染与数据解压能力。','3'],
  ['assets/three.txt','组件许可','保留 Three.js 三维渲染库的版权与许可。','3'],
  ['assets/fflate.txt','组件许可','保留 fflate 数据压缩库的版权与许可。','3']
]
const stages = [
  ['选一套能看清连接关系的总成','产品名录、手册、现有模型和改装目标。','按型号核对资料，再按展示和开发价值推荐产品及零件，列出缺口和工作量。','可勾选总成、样件和交付格式的选择表。','你来决定范围。选中多套时，也只先做一个样件。','selection','选择表局部 · 示例数据'],
  ['让同一零件在各份文件中对得上','同版图纸、STEP、接口数据和选定清单。','给每个零件实例编号，核对安装面、孔距与姿态。自研改进件另存版本。','装配模型、物料清单与接口待测项。','只有照片时，可说明可见外形，不能据此确定内部结构或公差。','overview','SO-101 · 总装与实例清单'],
  ['拆解动作也要有先后顺序','已经定位的零件、安装依据和运动约束。','把紧固件与连接面对应，检查各步移动方向、工具空间和零件间隙。','可选交互拆装、自动演示与 MP4。','爆炸图展示零件关系。实际能否沿该路径装入，还需单独验证。','exploded','SO-101 · 分解视图'],
  ['从三维接口追到二维尺寸','同版模型、图号、设计要求与配套件。','投影并剖切关键连接处，标注基准、尺寸和有依据的公差，核对紧固件规格。','按需交付 PDF、DXF 和 DWG 图纸。','参考图需要补齐工程定义。规格未核实的紧固件单列为候选。','SO101-A04-03','SO-101 · A04 末端连接剖面'],
  ['逐件打开，发现问题就返修','封存的样件、原始依据和核验记录。','独立审阅者核对几何、动作与图纸，读回文件。图册取最低页分，返修后重新封存、复审。','通过的样件包、评审记录及待测清单。','每件至少 90 分、证据齐全且无阻断项才通过。数字评审不等于生产放行。','SO101-001-02','SO-101 · 固定夹爪修订图']
]
function press(buttons,index) {
  buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)))
}
function show(i){
  const [title,input,action,result,note,img,caption]=stages[i]
  press(document.querySelectorAll('#step-list button'),i)
  $('#stage').textContent=title
  $('#io').innerHTML=['输入','处理','产物'].map((k,n)=>'<dt>'+k+'</dt><dd>'+[input,action,result][n]+'</dd>').join('')
  $('#decision').textContent=note
  $('#sample').src=i?'examples/so101/process/images/'+img+'.png':'site/selection.svg'
  $('#sample').alt=caption
  $('#preview').href=$('#sample').src
  $('#caption').textContent=caption+'　·　点击放大 ↗'
  if(i===4){
    const evidence=document.createElement('a')
    evidence.href='examples/so101/process/index.html#s6'
    evidence.className='link'
    evidence.textContent='　对比返修前后 →'
    $('#caption').append(evidence)
  }
}
function explain(button,[path,kind,description,steps]){
  $('#tree [aria-pressed="true"]')?.setAttribute('aria-pressed','false')
  button.setAttribute('aria-pressed','true')
  $('#kind').textContent=kind
  $('#filename').textContent=path
  $('#function').textContent=description
  $('#related').replaceChildren(...labels.map((label,i)=>{
    const a=document.createElement(steps.includes(i+1)?'a':'span')
    a.textContent=label
    if(a.tagName==='A'){
      a.href='#workflow'
      a.onclick=()=>show(i)
    }
    return a
  }))
}
if($('#tree')){
  const folders={'':$('#tree')}
  for(const item of directory){
    const parts=item[0].split('/'),name=parts.pop()
    let path=''
    for(const part of parts){
      const parent=folders[path]
      path+=part+'/'
      if(!folders[path]){
        const group=document.createElement('details')
        group.innerHTML='<summary>'+part+'/<small>'+directory.filter(([f])=>f.startsWith(path)).length+'</small></summary>'
        group.open=part==='references'
        parent.append(group)
        folders[path]=group
      }
    }
    const b=document.createElement('button')
    b.textContent=name
    b.setAttribute('aria-pressed','false')
    b.onclick=()=>{
      explain(b,item)
      if(matchMedia('(max-width:760px)').matches) $('.detail').scrollIntoView({block:'nearest'})
    }
    folders[path].append(b)
  }
  explain($('#tree button'),directory[0])
  document.querySelectorAll('#step-list button').forEach((b,i)=>b.onclick=()=>show(i))
  show(0)
  if(['#downloads','#studio'].includes(location.hash)) location.replace(location.hash==='#studio'?'studio.html':'resources.html#downloads')
}
if($('#copy')) $('#copy').onclick=async()=>{
  try{await navigator.clipboard.writeText($('#request').innerText);$('#copy').textContent='已复制'}
  catch{
    const range=document.createRange()
    range.selectNodeContents($('#request'))
    const s=getSelection()
    s.removeAllRanges()
    s.addRange(range)
    $('#copy').textContent='已选中，请手动复制'
  }
}
if($('#player')){
  const arm='examples/so101/results/arm/index.html'
  const modes=[
    ['#view=overview&role=follower','点选一个零件，查看实例编号和关联图纸。'],
    ['#view=explode&role=follower&plate=A&scope=end','移动爆炸滑块，观察末端零件怎样分离，再将它们复位。'],
    ['#view=steps&role=follower&plate=A&step=F02','从工序 F02 开始，看看两枚螺母为什么要先于舵机放入。'],
    ['#view=motion&role=both','播放动作，对比主臂和从臂的关节姿态。'],
    ['#view=draw&sheet=004&reader=both','对照教学图 004 与模型。查看修订后的 CAD 请进入资源中心的 I1 工业图。']
  ]
  const buttons=document.querySelectorAll('#modes button')
  function load(i){
    const [hash,tip]=modes[i]
    press(buttons,i)
    $('#open').href=arm+hash
    $('#tip').textContent=tip
    const frame=$('#frame iframe')||document.createElement('iframe')
    frame.title='SO-101 交互装配台'
    frame.allowFullscreen=true
    frame.src=arm+hash
    if(!frame.isConnected) $('#frame').replaceChildren(frame)
  }
  buttons.forEach((b,i)=>b.onclick=()=>load(i))
  $('#load').onclick=()=>load(0)
  $('#full').onclick=async()=>{
    if(!$('#frame iframe'))load(0)
    try{
      if(document.fullscreenElement) await document.exitFullscreen()
      else await $('#player').requestFullscreen()
    }catch{window.open($('#open').href,'_blank','noopener')}
  }
  document.addEventListener('fullscreenchange',()=>$('#full').textContent=document.fullscreenElement?'退出全屏':'全屏 ⛶')
  if(matchMedia('(min-width: 900px)').matches)load(0)
}
