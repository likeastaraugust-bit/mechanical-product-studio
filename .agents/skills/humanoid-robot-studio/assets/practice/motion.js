// Applied only to the practice viewer. STEP coordinates share the base's Z axis.
stop();
document.querySelector('footer').innerHTML = '<b id="angle"></b><input aria-label="时间" id="time" type="range" min="0" step=".01" value="0"><button id="run">播放</button> <button id="zero">复位</button>　<a href="interactive.html">查看拆装 ↗</a>';
const time = $('#time'), run = $('#run'), samples = D.samples;
time.max = samples.at(-1).time_s;
function show(t) {
  time.value = t;
  const i = Math.max(1,samples.findIndex(row=>row.time_s >= t));
  const a = samples[i-1], b = samples[i];
  const q = a.q.swing + (b.q.swing-a.q.swing)*(t-a.time_s)/(b.time_s-a.time_s);
  meshes[1].rotation.z = q;
  $('#angle').textContent = '绕 Z 轴　'+(q*180/Math.PI).toFixed(1)+'°　/　±90°　　'+t.toFixed(2)+' s';
  draw();
}
let handle, t0;
function pause() {cancelAnimationFrame(handle);handle=null;run.textContent='播放'}
function advance(now) {
  const t = Math.min(+time.max,Math.max(0,(now-t0)/1000));
  show(t);
  if(t>=+time.max) pause();else handle=requestAnimationFrame(advance)
}
run.onclick = ()=>{
  if(handle) return pause();
  if(+time.value>=+time.max) show(0);
  t0=performance.now()-1000*time.value;
  run.textContent='暂停';handle=requestAnimationFrame(advance)
};
time.oninput=()=>{pause();show(+time.value)};
$('#zero').onclick=()=>{pause();show(0)};
show(0);resize();run.click();
