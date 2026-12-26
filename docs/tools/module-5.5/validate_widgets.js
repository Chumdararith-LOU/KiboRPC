// Runs each calculator's script against a small simulated page: presets, values and invalid input.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-5.5');
function load(name){
 const html=fs.readFileSync(path.join(dir,name+'.html'),'utf8'),map=new Map();
 for(const m of html.matchAll(/<(input|button|b|p|div|select)\b([^>]*)>/g)){
  const at={};for(const a of m[2].matchAll(/([\w-]+)(?:="([^"]*)")?/g))at[a[1]]=a[2]??'';
  if(!at.id)continue;
  const v=m[1]==='select'?html.slice(m.index).match(/<option value="([^"]*)">/)[1]:(at.value??'');
  map.set(at.id,{value:v,textContent:'',innerHTML:'',listeners:{},addEventListener(t,f){this.listeners[t]=f},
   checkValidity(){if(at.type!=='number')return true;const n=Number(this.value);return this.value!==''&&n>=Number(at.min)&&n<=Number(at.max)}});
 }
 const get=id=>map.get(id)||null;
 vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],vm.createContext({document:{getElementById:get,body:{}},window:{addEventListener(){}}}));
 return {get,set(id,v){get(id).value=String(v);get(id).listeners.input()},click(id){get(id).onclick()}};
}
const eq=(w,id,v)=>assert.strictEqual(w.get(id).textContent,v,id+' = '+w.get(id).textContent);
let w=load('slack-calculator');eq(w,'leg','0.530');eq(w,'total','6.36');w.click('code');eq(w,'leg','0.392');eq(w,'total','4.70');w.click('short');eq(w,'sp','1.198');w.click('long');eq(w,'sp','0.250');w.set('a',0);eq(w,'leg','—');
w=load('arrival-simulator');eq(w,'dist','6.40');eq(w,'wa','7.5');eq(w,'audit','Yes');eq(w,'safe','Yes');w.click('back');eq(w,'dist','1.60');w.click('bold');eq(w,'audit','No');eq(w,'lv','No');eq(w,'safe','No');w.set('c',-1);eq(w,'dist','—');
w=load('geometry-calculator');eq(w,'mid','0.00');eq(w,'real','4.00');eq(w,'model','8.00');w.click('right');assert(Math.abs(parseFloat(w.get('mid').textContent)-4)<0.05);w.click('back');eq(w,'mid','8.00');eq(w,'real','12.00');w.set('l1',0);eq(w,'mid','—');
w=load('fits-calculator');eq(w,'limit','285.4');eq(w,'count','0 of 4');w.set('diff',1);eq(w,'count','0 of 4');w.click('raw');eq(w,'count','1 of 4');w.set('diff',0);eq(w,'count','4 of 4');w.set('p',.5);eq(w,'count','—');
w=load('score-calculator');eq(w,'s3','113.67');eq(w,'sl','126.84');eq(w,'win','Lower grade');eq(w,'be','6.91');w.click('low');eq(w,'win','Lv3 route');w.set('bonus',0);eq(w,'be','9.41');w.set('k',12);eq(w,'be','—');
w=load('audit-stepper');eq(w,'tier','Tier 1');w.click('b7');eq(w,'tier','Tier 2');eq(w,'shift','3.5');w.click('b8');eq(w,'tier','Tier 2');w.click('b12');eq(w,'tier','Tier 3');w.click('noturn');eq(w,'early','0.0');w.set('g',-1);eq(w,'tier','—');
console.log('PASS: 6 calculators — presets, expected values and invalid input.');
