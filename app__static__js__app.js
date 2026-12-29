let currentProject = null, scene, camera, renderer, animationId;
const $ = id => document.getElementById(id);
async function api(url, options={}) { const r=await fetch(url,{headers:{'Content-Type':'application/json'},...options}); const d=await r.json(); if(!r.ok) throw new Error(d.error||'Request failed'); return d; }
$('generate').addEventListener('click', async()=>{const idea=$('idea').value.trim();if(idea.length<8){$('status').textContent='Please describe your project in at least 8 characters.';return;} $('generate').disabled=true;$('status').textContent='Generating project concept…';try{const r=await api('/api/projects',{method:'POST',body:JSON.stringify({idea})});await loadProject(r.project_id);$('status').textContent=`Project generated (${r.generation_mode} mode).`; }catch(e){$('status').textContent=e.message;}finally{$('generate').disabled=false;}});
async function loadProject(id){const p=await api(`/api/projects/${id}`);currentProject=p;$('workspace').classList.remove('hidden');$('project-title').textContent=p.title;$('description').textContent=p.description;$('component-count').textContent=`${p.components.length} parts`;$('download').href=`/projects/${p.id}/report.pdf`;
$('components').innerHTML=p.components.map(c=>`<div class="component" data-code="${esc(c.code)}"><strong>${esc(c.name)}</strong><small>${esc(c.code)} · ${esc(c.material)}</small><p class="small muted">${esc(c.function)}</p></div>`).join('');
$('architecture').innerHTML=(p.connections||[]).length ? p.connections.map(r=>{
  const name=code=>p.components.find(c=>c.code===code)?.name||code;
  return '<div class="arch-node">'+esc(name(r.source_id))+' · '+esc(r.relation)+' → '+esc(name(r.target_id))+'</div>';
}).join('') : '<span class="muted">No saved relationships for this project.</span>' ;render3D(p.components,p.connections||[]);$('failures').innerHTML='';$('failure-note').textContent=p.failures.length?`${p.failures.length} stored findings.`:'Run the analysis to generate a preliminary failure list.';if(p.failures.length)showFailures(p.failures);}
$('analyse').addEventListener('click',async()=>{if(!currentProject)return;$('analyse').disabled=true;$('failure-note').textContent='Screening components…';try{const d=await api(`/api/projects/${currentProject.id}/analyse`,{method:'POST',body:'{}'});showFailures(d.results);$('failure-note').textContent=d.notice;}catch(e){$('failure-note').textContent=e.message;}finally{$('analyse').disabled=false;}});
function showFailures(items){$('failures').innerHTML=items.map(f=>`<div class="failure"><div><h4>${esc(f.component||f.component_code)} — ${esc(f.failure_mode)}</h4><p><b>Cause:</b> ${esc(f.cause)}</p><p><b>Effect:</b> ${esc(f.effect||'Potential performance or reliability impact.')}</p><p><b>RPN:</b> ${f.rpn} (S ${f.severity??'—'} × O ${f.occurrence??'—'} × D ${f.detection??'—'})</p><p><b>Recommendation:</b> ${esc(f.recommendation)}</p></div><span class="risk ${esc(f.risk)}">${esc(f.risk)}</span></div>`).join('');}
function esc(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
let disposePreview;
function render3D(parts, relationships) {
  if (disposePreview) disposePreview();
  const host=$('viewer'); host.replaceChildren();
  $('scene-detail').textContent='Conceptual models and illustrative dimensions. Select a component to inspect it.';
  const sceneParts=parts.map(p=>({...p,id:p.code,description:p.function}));
  disposePreview=window.createAssemblyPreview(host,{parts:sceneParts,relationships},$('scene-detail'),$('reset-scene'));
}
document.querySelectorAll('[data-project]').forEach(b=>b.addEventListener('click',()=>loadProject(b.dataset.project).catch(e=>alert(e.message))));
