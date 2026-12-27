'use strict';
const byId = id => document.getElementById(id);
const q = byId('q'), group = byId('group'), held = byId('held');
const esc = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const link = (url,name) => url ? '<a href="'+esc(url)+'" target="_blank" rel="noopener">'+esc(name)+'</a>' : '';
const code = r => r.料号.split('.').pop();
function card(r) {
  const id = code(r), page = r.图册页;
  const pdf = 'RP1-28DOF.pdf#page='+page;
  const row = (label,value) => '<dt>'+esc(label)+'</dt><dd>'+value+'</dd>';
  const field = (label,value) => row(label,esc(value || '未列'));
  const trace = (name,url,number) => row(name,number ? link(url,'第 '+number+' 行 ↗') : '未匹配');
  return '<article><div class="id"><a href="#'+id+'">'+esc(r.料号)+'</a><span>'+esc(r.工艺分组)+'　× '+esc(r.用量)+'</span></div>'+
    '<h2>'+esc(r.名称)+'</h2><p>'+esc(r.加工表材料 || '材料未列')+' · '+esc(r.整机分组 || '整机分组未列')+'</p>'+
    (r.疑义 ? '<p class="hold"><strong>隔离</strong>　'+esc(r.疑义)+'</p>' : '')+
    (page ? '<a href="'+pdf+'" target="_blank" rel="noopener"><img src="thumbs/'+id+'.png" loading="lazy" width="580" height="411" alt="'+id+' 第 '+page+' 页图纸"></a>' : '<p>缺同号原件，未出图。</p>')+
    '<div class="actions">'+(page ? link(pdf,'图册第 '+page+' 页') : '')+link(r.原始STEP,'原 STEP ↗')+link(r.CMF图,'CMF ↗')+'</div>'+
    '<details><summary>尺寸与来源记录</summary><dl>'+
    field('XYZ 外廓',r.XYZ外廓毫米 && r.XYZ外廓毫米+' mm')+
    field('原 STEP',r.STEP有效性)+
    (id==='M000663' ? row('图页依据',link('M000663.json','六处引用修复候选')) : '')+
    field('模型名称',r.模型名)+field('加工表版次',r.加工表版次)+trace('加工表',r.加工表,r.加工表行)+
    trace('整机总表',r.整机表,r.整机总表行)+field('总表名称',r.整机表名)+
    trace('CMF 表',r.CMF表,r.CMF行)+field('CMF 材料',r.CMF材料)+field('CMF 工艺',r.CMF工艺)+
    (r.备注 ? field('备注',r.备注) : '')+(page ? field('SHA-256',r.STEP摘要) : '')+'</dl></details></article>';
}
const sorted = [...parts].sort((a,b)=>(a.图册页 || Infinity)-(b.图册页 || Infinity));
function render(){
  const words = q.value.trim().toLowerCase().split(/\s+/);
  const rows = sorted.filter(r=>{
    const text = [r.料号,r.名称,r.工艺分组,r.疑义,r.备注,r.整机分组,r.整机表名,r.加工表材料,r.CMF材料,r.CMF工艺,r.模型名,r.颜色].join(' ').toLowerCase();
    return (!group.value || r.工艺分组===group.value) && (!held.checked || r.疑义) && words.every(w=>text.includes(w));
  });
  byId('count').textContent = rows.length ? rows.length+' 个料号　/　单机 '+rows.reduce((n,r)=>n+Number(r.用量),0)+' 件　/　'+rows.filter(r=>r.图册页).length+' 页' : '没有匹配项，请调整关键词或重置筛选。';
  byId('cards').innerHTML = rows.map(card).join('');
}
function navigate(){
  const hash = location.hash.slice(1);
  q.value = parts.some(r=>code(r)===hash) ? hash : '';
  group.value = '';
  held.checked = hash==='held';
  render();
  if(q.value) document.querySelector('article details').open = true;
  window.scrollTo(0,0);
}
function changed(){
  if(location.hash) history.replaceState(null,'',location.href.split('#')[0]);
  render();
  if(window.scrollY > document.querySelector('main').offsetTop) window.scrollTo(0,document.querySelector('main').offsetTop);
}
for(const input of [q,group,held]) input.addEventListener('input',changed);
byId('reset').onclick=()=>{q.value='';group.value='';held.checked=false;changed();};
window.addEventListener('hashchange',navigate);
navigate();
