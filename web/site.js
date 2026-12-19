const views = [
  ['living','Living room','The corner fireplace and the passage into the dining area connect the original rooms to the rear wing.'],
  ['street','Street elevation','The gable, verandah and chimney pair frame the entrance. The fence and trees are hidden for this view.'],
  ['bedroom','Front bedroom','A diagonal fireplace and tall window face the original bedroom. Check the robe position on site.'],
  ['dining','Dining room','The exposed brick wall runs towards the doors to the side courtyard.'],
  ['kitchen','Kitchen','The rear window sits between the two cabinet runs. The returns are estimated from photographs.'],
  ['bath','Bathroom','The vanity faces the bath. The laundry shares this space, near the hall entrance.'],
  ['cutaway','Furnished cutaway','See how the hall connects the front rooms to the living space and how the rear wing wraps the courtyard.'],
  ['plan','Site overview','From the street at the bottom of the plan to the rear lane at the top. Site edges are indicative.']
];
const drawings = [['01','Ground floor'],['02','Site and roof'],['03','Elevations'],['06','Sections'],['07','Material palette']];
const el = id => document.getElementById(id);
async function share(button, path) {
  const url = new URL(path, document.baseURI).href;
  try {
    await navigator.clipboard.writeText(url);
    const original = button.textContent;
    button.textContent = 'Link copied';
    button.disabled = true;
    setTimeout(()=>{button.textContent=original; button.disabled=false;},1500);
  } catch { window.prompt('Copy this link:', url); }
}
let current = 0;
function show(index, update=true) {
  current = (index + views.length) % views.length;
  const [slug,name,caption] = views[current];
  el('count').textContent = `View 0${current+1} / 0${views.length}`;
  el('large').src = el('imageLink').href = `e03/${slug}.jpg`;
  el('large').alt = name;
  el('name').textContent = name;
  el('description').textContent = caption;
  el('openView').href = `e03/model.html#${slug}`;
  [...el('thumbnails').children].forEach((b,i)=> b.setAttribute('aria-pressed',i===current));
  if(update) history.replaceState(null,'',`?view=${slug}#views`);
}
views.forEach(([slug,name],i)=>{
  const b = document.createElement('button');
  b.title = name;
  b.innerHTML = `<img src="e03/${slug}.jpg" alt="${name}">`;
  b.onclick = ()=>show(i);
  el('thumbnails').append(b);
});
el('next').onclick=()=>show(current+1);
el('prev').onclick=()=>show(current-1);
el('shareView').onclick=()=>share(el('shareView'),`?view=${views[current][0]}#views`);
function restore() {
  const requested = new URLSearchParams(location.search).get('view');
  show(Math.max(0,views.findIndex(v=>v[0]===requested)),false);
}
restore();window.addEventListener('popstate',restore);
for(const [number,name] of drawings) {
  const sheet = document.createElement('article');
  sheet.className='sheet';
  const link=`e03/sheet-${number}.pdf`;
  sheet.innerHTML=`<a href="${link}"><img loading="lazy" src="e03/sheet-${number}.png" alt=""><span class="sheet-id">E03-${number} · PDF</span><strong>${name} ↗</strong></a><button class="share" aria-label="Copy ${name} link">Copy sheet link</button>`;
  const button=sheet.querySelector('button');
  button.onclick=()=>share(button,link);
  el('sheets').append(sheet);
}
