// Runs inside the same offline Three.js scope as the E03 viewer.
const choices = {
  existing: ['Existing','E03 · Separate study and hall, with a combined bathroom and laundry.'],
  'option-a': ['Option A','Concept A · Central suite. The family bathroom and laundry move to the rear addition.'],
  'option-b': ['Option B','Concept B · Rear suite. The family bathroom and laundry stay near the existing wet area.']
};
const tabs = document.querySelectorAll('[data-design]');
let roof = false;
function displayDesign() {
  const slug = location.hash.slice(1);
  const [group, description] = Object.hasOwn(choices,slug) ? choices[slug] : choices.existing;
  for(const item of Mp) {
    const fixed = ['Fences','Site'].includes(item.group);
    const covering = item.group === group+' rear roofs' || item.group === 'Main house roof + verandah';
    const overhead = /Lintel|head frame|Slider head|Header|Cornice|Crown|Wall cabinet/i.test(item.n);
    item.m.visible = fixed || (item.group === group && (roof || !overhead)) || (roof && covering);
  }
  for(const tab of tabs) tab.setAttribute('aria-pressed',tab.textContent===group);
  Io('desc').textContent = description + ' Not for construction.';
  Io('roof').textContent = roof ? 'Hide roof' : 'Show roof';
  Io('share').textContent = 'Copy design link';
  document.title = group+' · Compare designs · Reno 137';
  Uo();
}
function setView(view) {
  const portrait = ki.clientWidth < ki.clientHeight;
  const ratio = ki.clientWidth/ki.clientHeight;
  const height = Math.max(22,32/ratio);
  Object.assign(Ye,{left:-height*ratio/2,right:height*ratio/2,top:height/2,bottom:-height/2});
  if(view==='Plan') {
    vn.target.set(0,0,0); Ye.position.set(0,50,.001); Ye.zoom=height/Math.max(36,12/ratio); roof=false;
  } else if(view==='Rear') {
    vn.target.set(0,.5,-4.8); Ye.position.set(3,45,1); Ye.zoom=height/Math.max(16,13/ratio); roof=false;
  } else if(view==='Reset') {
    vn.target.set(0,.7,0);Ye.position.set(...(portrait?[10,55,33]:[42,48,19]));
    Ye.zoom=portrait?height/Math.max(38,20/ratio):1;roof=false;
  }
  Ye.updateProjectionMatrix();vn.update();displayDesign();
}
for(const tab of tabs) tab.onclick=()=>{location.hash=tab.dataset.design;};
for(const button of document.querySelectorAll('aside button')) button.onclick=()=>{
  const text=button.textContent;
  if(button.id==='roof') {roof=!roof;displayDesign();}
  else if(text==='+'||text==='−') {
    Ye.zoom=Math.max(.42,Math.min(12,Ye.zoom*(text==='+'?1.3:1/1.3)));Ye.updateProjectionMatrix();Uo();
  } else setView(text);
};
Io('share').onclick=async()=>{
  const url = location.href.split('#')[0]+'#'+document.querySelector('nav [aria-pressed=true]').dataset.design;
  try {await navigator.clipboard.writeText(url);Io('share').textContent='Link copied';}
  catch {window.prompt('Copy this design link:',url);}
};
vn.addEventListener('change',Uo);
window.addEventListener('hashchange',displayDesign);
window.addEventListener('resize',()=>setView('Resize'));
setView('Reset');
