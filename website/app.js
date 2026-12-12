const $ = (id) => document.getElementById(id);
let evidence, selected, checkpoint = 0, timer, undo;
const storageKey = 'entropy-check-notes-v1';
let notes = {};
try { notes = JSON.parse(localStorage.getItem(storageKey) || '{}'); if (!notes || Array.isArray(notes) || typeof notes !== 'object') notes = {}; } catch { notes = {}; }
const number = (x) => Math.abs(x) < 1e-9 ? '0' : x.toFixed(6);
const svg = (body, width, height, label) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" role="img" aria-label="${label}" class="gradient-svg">${body}</svg>`;
function populateSettings() {
  const rows = evidence.summary.rows.filter(r => r.model === $('model').value && r.partial);
  $('setting').replaceChildren(...rows.map(r => new Option(r.probabilities.map(p => p.toFixed(1)).join(' · '), r.id.replace('-partial', ''))));
  if ($('model').value === 'coin') $('setting').value = 'coin-01';
  renderSetting();
}
function renderSetting() {
  selected = evidence.summary.rows.find(r => r.id === `${$('setting').value}-${$('partial').checked ? 'partial' : 'all'}`);
  const r = selected, n = evidence.native.rows.find(n => n.id === r.id);
  $('verdict').replaceChildren();
  const strong = document.createElement('b');
  strong.textContent = r.source_pass ? 'Source and reference agree.' : r.source_opposite_direction ? 'The source points in the opposite direction.' : 'The source misses the reference.';
  $('verdict').append(strong, document.createTextNode(` Corrected gradient: ${r.corrected_pass ? 'matches' : 'does not match'}. Setting ${r.id}.`));
  $('valid-description').textContent = !r.partial ? 'All outcomes count. The valid mass stays at one.' : r.model === 'coin' ? 'Only the true outcome counts as valid.' : r.model === 'bits' ? 'Only outcomes with exactly one set bit count as valid.' : 'Only tree depths of at least two count as valid. This is a depth feature, not a full tree-value distribution.';
  $('outcomes').replaceChildren(...n.outcomes.map(o => {
    const div = document.createElement('div'); div.className = `outcome ${o.valid ? '' : 'invalid'}`;
    const label = document.createElement('div'); label.className = 'label';
    const text = document.createElement('span'); text.textContent = `${r.model === 'tree-depth' ? 'Depth ' : ''}${o.value} · ${o.valid ? 'valid' : 'excluded'}`;
    const p = document.createElement('span'); p.textContent = `${(o.probability * 100).toFixed(2)}%`;
    label.append(text, p);
    const track = document.createElement('div'); track.className = 'track'; track.setAttribute('aria-hidden', 'true');
    const fill = document.createElement('div'); fill.className = 'fill'; fill.style.width = `${o.probability * 100}%`;
    track.append(fill); div.append(label, track); return div;
  }));
  $('objective').textContent = `Valid mass Z = ${number(r.valid_mass)} · Entropy S = ${number(-r.negative_spec_entropy)}`;
  const max = Math.max(.05, ...r.finite_gradient.map(Math.abs), ...r.source_gradient.map(Math.abs), ...r.corrected_gradient.map(Math.abs));
  const width = Math.max(340, Math.min(510, $('gradient').clientWidth)), center = (width+50)/2, scale = (width-150)/2/max, height = r.finite_gradient.length * 100 + 50;
  let body = `<line x1="${center}" y1="5" x2="${center}" y2="${height-30}" stroke="var(--muted)"/><text x="70" y="${height-8}">negative</text><text x="${center-4}" y="${height-8}">0</text><text x="${width-80}" y="${height-8}">positive</text>`;
  r.finite_gradient.forEach((x,i) => {
    const y = i*100+25; body += `<text x="8" y="${y+20}">logit ${i+1}</text>`;
    [r.finite_gradient[i],r.source_gradient[i],r.corrected_gradient[i]].forEach((v,j) => {
      body += `<line x1="${center}" x2="${center+v*scale}" y1="${y+j*22}" y2="${y+j*22}" stroke="var(--${['blue','rust','green'][j]})" stroke-width="7"/><circle cx="${center+v*scale}" cy="${y+j*22}" r="4" fill="var(--${['blue','rust','green'][j]})"/>`;
    });
  });
  $('gradient').innerHTML = svg(body, width, height, 'Loss gradients on a common signed axis. Exact values follow in the table.');
  $('gradient-table').replaceChildren(...r.finite_gradient.map((v,i) => {
    const tr = document.createElement('tr');
    [i+1,v,r.source_gradient[i],r.corrected_gradient[i],r.valid_mass_gradient[i]].forEach((n,j) => {const td=document.createElement('td');td.textContent=j ? number(n) : n;tr.append(td);});return tr;
  }));
  $('note-preview').textContent = typeof notes[r.id] === 'string' && notes[r.id] ? notes[r.id] : 'No note saved for this setting.';
  $('undo').disabled = !undo || undo.id !== r.id;
}
function paths() { return ['source','corrected'].map(arm => evidence.reference.trajectories.find(t => t.model === $('path-model').value && t.initial_probability === Number($('initial').value) && t.arm === arm)); }
function renderPath() {
  if (!evidence) return;
  const pair = paths(); $('scrub').value = checkpoint; $('step-value').value = `${checkpoint} / 600`;
  const max = Math.max(.1,...pair.flatMap(p => p.steps.map(s => s.spec_entropy))) * 1.05;
  const width = Math.max(340, Math.min(820, $('path-chart').clientWidth));
  const x = s => 55+s/600*(width-85), y = s => 205-s/max*175;
  let b = `<line x1="55" x2="${width-30}" y1="205" y2="205" stroke="var(--muted)"/><line x1="55" x2="55" y1="30" y2="205" stroke="var(--muted)"/><text x="8" y="32">${max.toFixed(2)}</text><text x="30" y="208">0</text><text x="55" y="232">step 0</text><text x="${width-95}" y="232">step 600</text>`;
  pair.forEach((p,i) => {
    b += `<polyline points="${p.steps.map(s => `${x(s.step)},${y(s.spec_entropy)}`).join(' ')}" fill="none" stroke="var(--${i?'green':'rust'})" stroke-width="2" opacity=".45"/>`;
    b += `<polyline points="${p.steps.slice(0,checkpoint+1).map(s => `${x(s.step)},${y(s.spec_entropy)}`).join(' ')}" fill="none" stroke="var(--${i?'green':'rust'})" stroke-width="3"/><circle cx="${x(checkpoint)}" cy="${y(p.steps[checkpoint].spec_entropy)}" r="5" fill="var(--${i?'green':'rust'})"/>`;
  });
  $('path-chart').innerHTML = svg(b,width,250,'Restricted-entropy paths. The table gives exact values at the chosen checkpoint.');
  $('path-table').replaceChildren(...pair.map(p => {
    const s=p.steps[checkpoint], tr=document.createElement('tr');
    [p.arm==='source'?'Source formula':'Corrected',number(s.spec_entropy),number(s.valid_mass),s.probabilities.map(number).join(' · ')].forEach(v=>{const td=document.createElement('td');td.textContent=v;tr.append(td);});return tr;
  }));
}
function stop() { clearInterval(timer); timer=undefined; $('play').textContent='Play path'; }
function notify(text) { $('notice').textContent=text; }
function persist() { try {localStorage.setItem(storageKey,JSON.stringify(notes));return true;} catch {notify('Browser storage unavailable. Your note remains in this tab and can be exported.');return false;} }
$('theme').onclick=()=>{const dark=document.body.classList.toggle('dark');$('theme').setAttribute('aria-pressed',String(dark));$('theme').textContent=dark?'Light theme':'Dark theme';};
$('model').onchange=populateSettings; $('setting').onchange=renderSetting; $('partial').onchange=renderSetting;
$('path-model').onchange=$('initial').onchange=()=>{stop();checkpoint=0;renderPath();};
$('scrub').oninput=()=>{stop();checkpoint=Number($('scrub').value);renderPath();};
$('step').onclick=()=>{stop();checkpoint=Math.min(600,checkpoint+20);renderPath();};
$('reset').onclick=()=>{stop();checkpoint=0;renderPath();};
$('play').onclick=()=>{
  if(timer){stop();return;}
  if(matchMedia('(prefers-reduced-motion: reduce)').matches){checkpoint=Math.min(600,checkpoint+20);renderPath();notify('Reduced motion: advanced one static checkpoint.');return;}
  if(checkpoint===600)checkpoint=0;
  $('play').textContent='Pause path';timer=setInterval(()=>{checkpoint=Math.min(600,checkpoint+20);renderPath();if(checkpoint===600)stop();},180);
};
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
new IntersectionObserver(entries=>{if(entries.some(e=>!e.isIntersecting))stop();}).observe($('paths'));
$('edit').onclick=()=>{stop();$('note').value=typeof notes[selected.id]==='string'?notes[selected.id]:'';document.querySelector('dialog').showModal();};
$('save').onclick=()=>{undo={id:selected.id,old:notes[selected.id]};notes[selected.id]=$('note').value;const ok=persist();renderSetting();if(ok)notify('Note saved in this browser.');};
$('undo').onclick=()=>{if(!undo)return;if(undo.old===undefined)delete notes[undo.id];else notes[undo.id]=undo.old;undo=undefined;const ok=persist();renderSetting();if(ok)notify('Previous note restored.');};
$('export').onclick=()=>{
  const record={schema:'entropy-check-review-v1',setting:selected,native:evidence.native.rows.find(r=>r.id===selected.id),note:typeof notes[selected.id]==='string'?notes[selected.id]:'',reference_checkpoint:paths().map(p=>({model:p.model,initial_probability:p.initial_probability,arm:p.arm,state:p.steps[checkpoint]})),limits:evidence.summary.scope,reference_scope:evidence.reference.scope,source_commit:'fdc3ab864f4579918f2ef5a527e9c86b6866ab55'};
  const url=URL.createObjectURL(new Blob([JSON.stringify(record,null,2)+'\n'],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download=`entropy-check-${selected.id}.json`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);notify('Review exported with source-bound evidence and your note.');
};
async function load(){
  $('retry').hidden=true;$('load').textContent='Loading the saved evidence…';
  try{const response=await fetch('evidence.json');if(!response.ok)throw Error(`HTTP ${response.status}`);const data=await response.json();if(data.summary?.rows?.length!==78||data.native?.rows?.length!==78||data.reference?.trajectories?.length!==18)throw Error('Unexpected evidence shape');evidence=data;populateSettings();renderPath();$('application').hidden=false;['play','step','reset','scrub'].forEach(id=>$(id).disabled=false);$('load').textContent='78 saved native settings · independent reference · exact fresh replay';}
  catch(error){$('load').textContent=`Evidence could not be loaded (${error.message}). Check your connection and retry. No results have been substituted.`;$('retry').hidden=false;}
}
$('retry').onclick=load;load();

window.addEventListener('resize',()=>{if(evidence){renderSetting();renderPath();}});
