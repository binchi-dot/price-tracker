const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync('oil.html','utf8');
const source=JSON.parse(fs.readFileSync('oil-data.json','utf8'));
const elements=new Map();let blob;
function el(id){if(!elements.has(id))elements.set(id,{value:'',textContent:'',innerHTML:'',append(){},addEventListener(){}});return elements.get(id)}
const c=vm.createContext({console,Date,Blob,Set,Map,document:{getElementById:el,createElement(){return {click(){}}}},URL:{createObjectURL(b){blob=b;return 'blob:test'},revokeObjectURL(){}},setTimeout(){},window:{print(){}}});
vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],c);
assert(el('rows').innerHTML.includes('2025-01-10'));
assert(el('brands').innerHTML.includes('泰山'));
assert(el('coverage').innerHTML.includes('2024-12'));
vm.runInContext("$('brand').value='台糖';render()",c);
assert.equal(vm.runInContext('selected().length',c),2);
assert(!el('rows').innerHTML.includes('美食家'));
assert(el('rows').innerHTML.includes('915'));
vm.runInContext("$('start').value='2026-12-01';render()",c);
assert.equal(vm.runInContext('selected().length',c),1);
vm.runInContext("$('brand').value='';$('search').value='吉立';render();exportCSV()",c);
// Weekly observations grow: compare IDs against source records, not a frozen count.
const expected=source.records.filter(r=>r.seller==='吉立食品'&&r.date>='2026-12-01').map(r=>r.id).sort();
assert.deepStrictEqual(Array.from(vm.runInContext('selected().map(r=>r.id)',c)).sort(),expected);
assert.equal(vm.runInContext('new Set(selected().map(r=>r.brand)).size',c),3);
assert(!el('charts').innerHTML.includes('<polyline')); // Never bridge missing months with lines.
assert(!el('rows').innerHTML.includes('NaN'));
(async()=>{const s=await blob.text();assert(s.includes('來源SHA256'));assert(s.includes('通路標價'));assert(!s.includes('陽明'));console.log('PASS oil brand/date/search filters, no gap interpolation, source-preserving CSV');})();
