'use strict';

// Public scenarios only. Amounts are AUD including GST. Areas in hundredths of m².
const inputs = [
  {name:'Low', rate:2500, ensuite:15750, bath:21000, kitchen:26250, laundry:9000, alterations:14000, slider:8000, joinery:4000, services:8000, wc:3500, reserve:10, fees:12000},
  {name:'Working', rate:3500, ensuite:22050, bath:28350, kitchen:36750, laundry:14000, alterations:22000, slider:15000, joinery:7000, services:18000, wc:6000, reserve:15, fees:22000},
  {name:'High', rate:5000, ensuite:31500, bath:36750, kitchen:47250, laundry:22000, alterations:35000, slider:24000, joinery:12000, services:35000, wc:10000, reserve:20, fees:36000},
];
const get = id => document.getElementById(id);
const money = new Intl.NumberFormat('en-AU',{style:'currency',currency:'AUD',minimumFractionDigits:0,maximumFractionDigits:0});
const dollars = value => money.format(value);
const presets = document.querySelectorAll('[data-scenario]');
let base;
function select(index) {
  base = inputs[index];
  for (const button of presets) button.setAttribute('aria-pressed',Number(button.dataset.scenario) === index);
  get('rate').value = base.rate;
  get('reserve').value = base.reserve;
  get('saving').max = base.services;
  get('saving').value = 0;
  get('wc').checked = get('credit').checked = true;
  update();
}
function update() {
  const rate = get('rate').valueAsNumber;
  const saving = get('saving').valueAsNumber;
  const reserve = get('reserve').valueAsNumber;
  const wc = get('wc').checked ? base.wc : 0;
  const credit = get('credit').checked ? 500 : 0;
  const changed = rate !== base.rate || saving || reserve !== base.reserve || !wc || !credit;
  get('scenario').textContent = `${base.name} scenario${changed?' · adjusted':''} / AUD including GST`;
  get('rate-value').value = dollars(rate);
  get('saving-value').value = dollars(saving);
  get('reserve-value').value = reserve+'%';
  const rows = [
    ['Basic extension',rate*2014/100,rate*2120/100,'builder'],
    ['Ensuite',base.ensuite,base.ensuite,'ensuite'],
    ['Family bathroom',base.bath,base.bath,'bathroom'],
    ['Kitchen',base.kitchen,base.kitchen,'kitchen'],
    ['Separate laundry',base.laundry,base.laundry],
    ['Existing walls, doors and finishes',base.alterations,base.alterations],
    ['Rear slider and opening',base.slider,base.slider],
    ['Wardrobe and joinery',base.joinery,base.joinery],
    ['Extra drains, services and site works',base.services,base.services-saving],
    ['Third WC room',0,wc],
    ['Less overlapping finishes',-credit*1690/100,-credit*418/100,'overlap'],
  ];
  const works = [1,2].map(i=>rows.reduce((sum,row)=>sum+row[i],0));
  const risk = works.map(n=>n*reserve/100);
  const totals = works.map((n,i)=>n+risk[i]+base.fees);
  rows.push(['Construction subtotal',...works,'total'],[`Reserve · ${reserve}%`,...risk],
    ['Design, surveys and approvals',base.fees,base.fees],['Project estimate',...totals,'total']);
  const body = get('items');
  body.replaceChildren();
  for (const [label,a,b,basis] of rows) {
    const tr = body.insertRow();
    const th = document.createElement('th');
    th.scope='row'; th.textContent=label; tr.append(th);
    if (basis==='total') tr.className='subtotal';
    else {
      const note=document.createElement(basis?'a':'small');
      if (basis) note.href='#'+basis;
      note.textContent=!basis?'Allowance':basis==='overlap'?'Assumed credit':basis==='builder'&&rate!==base.rate?'Adjusted rate · source':'WTD guide';
      th.append(note);
    }
    for (const n of [a,b]) tr.insertCell().textContent = n===0?'$0':dollars(n);
  }
  get('total-a').textContent=dollars(totals[0]);
  get('total-b').textContent=dollars(totals[1]);
  const delta = Math.round((totals[1]-totals[0])*100)/100;
  const message = delta===0?'Both estimates are equal.':`Option B is ${dollars(Math.abs(delta))} ${delta>0?'more':'less'} than A.`;
  get('difference').textContent = message;
  get('summary').textContent = `A ${dollars(totals[0])}   /   B ${dollars(totals[1])}   ·   ${message}`;
  const threshold = works[1]-works[0]+saving;
  get('drivers').textContent = `Before the reserve, B adds ${dollars(rate*106/100)} for the extra 1.06 m²` +
    (wc ? `, plus ${dollars(wc)} for the third WC` : '') +
    (credit ? `, plus ${dollars(credit*1272/100)} because less of B’s extension receives the finish credit` : '') +
    (saving ? `. The assumed services saving offsets ${dollars(saving)} of B’s cost` : '') + '.';
  get('parity').textContent = `B would need ${dollars(threshold)} in total construction savings before the reserve to match A. ` +
    (threshold>base.services?'That’s more than the entire services allowance.':'The starting estimate assumes no savings from reusing plumbing.');
}
for(const button of presets) button.addEventListener('click',()=>select(Number(button.dataset.scenario)));
for(const control of document.querySelectorAll('.settings input')) control.addEventListener('input',update);
get('reset').onclick=()=>select(1);
select(1);
document.querySelectorAll('.calculator').forEach(panel=>panel.hidden=false);
