// Runs each calculator's script against a small simulated page: presets, values and invalid input.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-6.1');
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
let w=load('leg-race');eq(w,'stock','45.37');eq(w,'new','20.95');eq(w,'save','24.41');eq(w,'sets','The move');w.click('hop');eq(w,'sets','The turn');w.set('a',0);eq(w,'new','—');
w=load('fan-direction');eq(w,'cap','0.181');eq(w,'need','Yes');w.click('y');eq(w,'cap','0.100');eq(w,'need','No');w.click('z');eq(w,'cap','0.122');w.click('weak');assert(parseFloat(w.get('cap').textContent)<0.08);w.set('eta',0);eq(w,'cap','—');
w=load('lever-splitter');eq(w,'total','20.95');eq(w,'saved','24.41');w.click('none');eq(w,'saved','0.00');w.click('only');eq(w,'saved','7.72');
w=load('braking-calculator');eq(w,'dist','0.92');eq(w,'cmp','Shorter');w.click('stock');eq(w,'dist','2.00');w.click('logged');eq(w,'cmp','Longer');w.click('even');eq(w,'cmp','About the same');w.set('a',0);eq(w,'dist','—');
w=load('course-budget');eq(w,'total','163.2');eq(w,'ok','Yes');eq(w,'min','5.67');w.set('per',5.6);eq(w,'ok','No');w.click('low');eq(w,'total','180.0');w.click('high');eq(w,'total','240.0');w.click('fit');eq(w,'ok','Yes');w.set('legs',0);eq(w,'ok','—');
w=load('watchdog-simulator');eq(w,'res','FanAbort');eq(w,'sent','5');eq(w,'when','0.10');w.click('fixed');eq(w,'res','Stock stands by');eq(w,'sent','1');w.click('slow');eq(w,'res','FanAbort');eq(w,'when','2.50');w.set('gap',0);eq(w,'res','—');
console.log('PASS: 6 calculators — presets, expected values and invalid input.');
