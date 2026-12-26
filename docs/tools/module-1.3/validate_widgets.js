const fs=require('fs'),path=require('path'),assert=require('assert'),vm=require('vm');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-1.3');
function load(name){
 const html=fs.readFileSync(path.join(dir,name+'.html'),'utf8'),map=new Map(),radios=[];
 for(const m of html.matchAll(/<(input|button|b|p|div|strong)\b([^>]*)>/g)){
  const a={};for(const x of m[2].matchAll(/([\w-]+)(?:="([^"]*)")?/g))a[x[1]]=x[2]??'';
  const el={value:a.value||'',name:a.name||'',checked:'checked' in a,hidden:'hidden'in a,style:{},textContent:'',className:'',listeners:{},attrs:{},setAttribute(k,v){this.attrs[k]=v},addEventListener(type,fn){this.listeners[type]=fn}};
  if(a.id)map.set(a.id,el);if(a.type==='radio')radios.push(el);
 }
 const get=id=>{assert(map.has(id),'missing '+id+' for '+name);return map.get(id)};
 const document={getElementById:get,querySelectorAll:()=>radios,body:{getBoundingClientRect:()=>({height:100})}},window={addEventListener(){}};
 vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document,window});
 return {get,radios,set(id,v){get(id).value=String(v);get(id).listeners.input()},check(id,v){get(id).checked=v;get(id).listeners.change()},click(id){get(id).onclick()}};
}
let w=load('ticket-budget');assert.equal(w.get('runs').textContent,'450');assert.equal(w.get('total').textContent,'900');assert.equal(w.get('months').textContent,'7.50');assert.equal(w.get('three').textContent,'SE with only three runs per version: 12.25 points.');w.set('se',.5);assert.equal(w.get('runs').textContent,'1,800');assert.equal(w.get('months').textContent,'30.00');w.click('reset');assert.equal(w.get('months').textContent,'7.50');
w=load('score-audit');assert.equal(w.get('score').textContent,'162.01 pt');assert.equal(w.get('base').textContent,110);assert.equal(w.get('mult').textContent,'1.4728×');w.click('hard');assert.equal(w.get('score').textContent,'172.98 pt');w.click('veryhard');assert.equal(w.get('score').textContent,'188.14 pt');w.check('bonus',false);assert.equal(w.get('score').textContent,'150.51 pt');w.set('duration',300);assert.equal(w.get('score').textContent,'120.00 pt');w.click('normal');assert.equal(w.get('score').textContent,'162.01 pt');
for(const name of ['lab-a','lab-b','lab-c','lab-d']){w=load(name);assert(w.get('solution').hidden);w.click('show');assert(!w.get('solution').hidden);assert.equal(w.get('show').attrs['aria-expanded'],'true');w.click('show');assert(w.get('solution').hidden);}
w=load('quiz');assert.equal(w.get('score').textContent,'0/8');w.radios.find(r=>r.name==='q0'&&r.value==='0').onchange();assert.equal(w.get('score').textContent,'0/8');assert.equal(w.get('progress').textContent,'1 of 8 answered');
const a=[1,2,0,3,1,2,0,3];a.forEach((v,i)=>w.radios.find(r=>r.name==='q'+i&&Number(r.value)===v).onchange());assert.equal(w.get('score').textContent,'8/8');assert.equal(w.get('progress').textContent,'8 of 8 answered');w.click('reset');assert.equal(w.get('score').textContent,'0/8');
console.log('PASS: both calculators, values and presets, four solution reveals, quiz incorrect/correct behavior, completion and reset. Simulated DOM; not a browser rendering test.');
