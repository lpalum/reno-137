// Runs inside the archived viewer's bundled Three.js scope. Poses in local mm.
const views = {
  Street: [[3740,-9200,1800],[2570,0,2350],45],
  Living: [[1800,10900,1490],[4200,8100,1210],64],
  Dining: [[6240,15700,1520],[7250,10800,1180],65],
  Kitchen: [[6860,15100,1570],[6930,18200,1220],64],
  Bath: [[4110,12100,1490],[4320,14500,1170],78],
  Bedroom: [[2650,400,1500],[4390,3030,1140],70]
};
const position = ([x,y,z]) => new P(x/1000-3.75,z/1000+.15,11.5-y/1000);
const perspective = new Ae(60,1,.025,140);
const homeCamera = Ye;
let current = 'Cutaway';
function frame() {
  const ratio=ki.clientWidth/ki.clientHeight;
  if (Ye===homeCamera) {
    const h=Math.max(22,32/ratio)/2;
    Object.assign(Ye,{left:-h*ratio,right:h*ratio,top:h,bottom:-h});
  } else Ye.aspect=ratio;
  Ye.updateProjectionMatrix(); Uo();
}
function refresh() {
  const interior=Ye===perspective && current!=='Street';
  for(const {m,group,n} of Mp) {
    const roof=group==='Existing rear roofs'||group.startsWith('Main house');
    m.visible = (!roof||xi) && (xi||!/Lintel|head frame|Header|Cornice|Crown|Wall cabinet|Ceiling/i.test(n));
    if(current==='Street' && /Canopy|Trunk|Front fence|Body|Wheel|Cabin/.test(n)) m.visible=false;
    if(interior && roof) m.visible=false;
    if(n.startsWith('Ceiling')) m.visible=interior&&xi;
  }
  Io('roof').textContent=xi?'Hide roof':'Show roof';
  document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.textContent===current));
  Io('desc').textContent=current+'  /  E03 · Illustrative only · Not for construction';
  Uo();
}
function pose(name) {
  current=name;
  const view=views[name];
  vn.dispose(); Ye=view?perspective:homeCamera; vn=new $s(Ye,yi.domElement);
  vn.maxPolarAngle=1.54;vn.minZoom=.42;vn.maxZoom=12;vn.zoomToCursor=true;
  vn.addEventListener('change',Uo);
  Ye.zoom=1;xi=!!view;
  if(view) {
    Ye.position.copy(position(view[0]));vn.target.copy(position(view[1]));Ye.fov=view[2];
    vn.maxPolarAngle=3.1;
  } else {
    vn.target.set(0,.7,0);
    if(name==='Plan') {Ye.position.set(0,50,.001);Ye.zoom=Math.max(22,32*ki.clientHeight/ki.clientWidth)/39;}
    else if(name==='Passage') {vn.target.set(1.55,.5,.9);Ye.position.set(5.55,46,10.9);Ye.zoom=3.1;}
    else {Ye.position.set(42,48,19);Ye.zoom=ki.clientWidth>ki.clientHeight?1:1.4;}
  }
  vn.update();frame();refresh();
}
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{
  const name=b.textContent;
  if(b.id==='roof'){xi=!xi;refresh();}
  else if(name==='+'||name==='−'){Ye.zoom=Math.max(.42,Math.min(12,Ye.zoom*(name==='+'?1.3:1/1.3)));frame();}
  else pose(name==='Reset'?'Cutaway':name);
});
onresize=frame;pose('Cutaway');
