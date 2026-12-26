const $ = selector => document.querySelector(selector)
const {workflows,cases} = window.MPS
const labels = ['选品','建模','拆装','出图','评审']
const lineParam = () => new URLSearchParams(location.search).get('line')
let current, stages

function anchor(text, href) {
  const a = document.createElement('a')
  a.textContent = text
  a.href = href
  return a
}

function press(buttons,index) {
  buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)))
}

function show(i) {
  const [title,input,action,result,note,img,caption] = stages[i]
  press(document.querySelectorAll('#step-list button'),i)
  $('#stage').textContent = title
  $('#io').replaceChildren()
  for (const [name,value] of [['输入',input],['处理',action],['产物',result]]) {
    const dt=document.createElement('dt'), dd=document.createElement('dd')
    dt.textContent=name
    dd.textContent=value
    $('#io').append(dt,dd)
  }
  $('#decision').textContent = note
  $('#sample').src = img
  $('#sample').alt = caption
  $('#preview').href = img
  $('#caption').textContent = caption+'　·　点击放大 ↗'
  if(i===4 && current.id==='arm'){
    const evidence=anchor('　对比返修前后 →','examples/so101/process/index.html#s6')
    evidence.className='link'
    $('#caption').append(evidence)
  }
}

function displayWorkflow(w){
  current = w
  stages = w.stages
  const directory = w.files
  $('#tree').replaceChildren()
  $('#skill-path').textContent = w.skill+'/'
  $('#line-summary').textContent = w.summary+'  '+w.focus
  $('#line-title').textContent = w.name+' · '+directory.length+' 个文件'
  $('#line-links').replaceChildren(anchor('浏览五个步骤 ↓','#workflow'),
    ...cases.filter(c=>c.workflow===w.id).map(c=>anchor(c.name+' →',c.page)))
  $('#next').replaceChildren(anchor('查看对应案例　→','gallery.html?line='+w.id),
    anchor('使用说明与资源　→','resources.html#use-'+w.id))
  document.title=w.name+'工作流 · Mechanical Product Studio'
  buildTree(directory)
}

function buildTree(directory){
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

if(document.body.hasAttribute('data-home')){
  if(location.hash==='#studio') location.replace('studio.html')
  if(location.hash==='#downloads') location.replace('resources.html#downloads')
}
if($('.filters')){
  const filters=[...document.querySelectorAll('[data-select]')]
  function choose(line) {
    const index = Math.max(0,filters.findIndex(b=>b.dataset.select===line))
    const id = filters[index].dataset.select
    press(filters,index)
    if($('#tree')) displayWorkflow(workflows.find(w=>w.id===id))
    document.querySelectorAll('[data-line]').forEach(a=>{
      a.hidden=id!=='all' && a.dataset.line!==id
    })
  }
  for(const b of filters) b.onclick=()=>{
    choose(b.dataset.select)
    const url=new URL(location.href)
    url.searchParams.set('line',b.dataset.select)
    url.hash=''
    try {history.replaceState(null,'',url)}
    catch { /* file URLs in some browsers cannot be rewritten */ }
  }
  choose(lineParam())
}
for(const button of document.querySelectorAll('.copy-btn')){
  button.onclick=async()=>{
    const code=button.closest('.prompt').querySelector('code')
    try {
      await navigator.clipboard.writeText(code.innerText)
      button.textContent='已复制'
    } catch {
      const range=document.createRange()
      range.selectNodeContents(code)
      const s=getSelection()
      s.removeAllRanges()
      s.addRange(range)
      button.textContent='已选中，请手动复制'
    }
  }
}
if($('#player')){
  const item=cases.find(c=>c.id===document.body.dataset.case)
  const buttons=document.querySelectorAll('#modes button')
  function reflect(i){
    const [,url,tip]=item.modes[i]
    press(buttons,i)
    $('#open').href=url
    $('#tip').textContent=tip
  }
  window.addEventListener('message',event=>{
    if(event.source!==$('#frame iframe')?.contentWindow || event.data?.type!=='mps:mode') return
    const i=item.modes.findIndex(([,url])=>url.endsWith('#'+event.data.mode))
    if(i!==-1) reflect(i)
  })
  function load(i){
    const url=item.modes[i][1]
    reflect(i)
    const frame=$('#frame iframe')||document.createElement('iframe')
    frame.title=item.name+'交互工作台'
    frame.allowFullscreen=true
    frame.src=url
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
