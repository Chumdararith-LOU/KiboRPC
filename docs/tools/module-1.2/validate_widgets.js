const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const root = path.join(__dirname, '../docs/source/_static/interactive/module-1.2');
function load(name){
  const html = fs.readFileSync(path.join(root,name+'.html'),'utf8');
  const elements=new Map(), radios=[];
  function elem(attrs){return {value:attrs.value||'',name:attrs.name||'',checked:'checked' in attrs,hidden:'hidden' in attrs,style:{},textContent:'',attrs,listeners:{},addEventListener(type,cb){this.listeners[type]=cb},setAttribute(k,v){this.attrs[k]=v}}}
  for (const m of html.matchAll(/<(input|button|div|span|b|svg)\b([^>]*)>/g)){
    const attrs={};for(const a of m[2].matchAll(/([\w-]+)(?:="([^"]*)")?/g))attrs[a[1]]=a[2]||'';
    const el=elem(attrs);if(attrs.id)elements.set(attrs.id,el);if(attrs.type==='radio')radios.push(el);
  }
  const document={getElementById:id=>{assert(elements.has(id),name+': missing id '+id);return elements.get(id)},querySelectorAll:s=>s.includes('[name=difficulty]')?radios.filter(x=>x.name==='difficulty'):radios,querySelector:s=>document.querySelectorAll(s).find(x=>x.checked),body:{getBoundingClientRect:()=>({height:100})}};
  const window={addEventListener(){}};
  vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document,window,console});
  const get=id=>document.getElementById(id), set=(id,v)=>{let e=get(id);e.value=v;e.listeners.input()}, click=id=>get(id).onclick();
  return {get,set,click,radios};
}
let w=load('grading-calculator');assert.equal(w.get('result').textContent,'Lv2');w.click('reset');assert.equal(w.get('result').textContent,'Lv3');w.set('dist',10);assert.equal(w.get('result').textContent,'Lv3');w.set('dist',10.1);assert.equal(w.get('result').textContent,'Lv2');w.set('cen',30.1);assert.equal(w.get('result').textContent,'Lv0');
w=load('hold-simulator');assert.equal(w.get('initial').textContent,'Lv3');assert.equal(w.get('worst').textContent,'Lv2');w.click('reset');assert.equal(w.get('end').textContent,'6.0 cm');assert.equal(w.get('worst').textContent,'Lv3');
w=load('mission-strategy');assert.equal(w.get('scoreA').textContent,'105.0 pt');assert.equal(w.get('scoreB').textContent,'128.3 pt');assert.equal(w.get('difference').textContent,'23.33 pt difference');w.set('skips',0);assert.equal(w.get('winner').textContent,'Plan A wins');
w=load('lab-a');for(let i=0;i<6;i++){assert(w.get('answer'+i).hidden);w.click('reveal'+i);assert(!w.get('answer'+i).hidden);w.click('reveal'+i);assert(w.get('answer'+i).hidden)}
w=load('lv1-strategies');assert.equal(w.get('v2').textContent,'93.33 pt');assert.equal(w.get('winner').textContent,'Strategy A wins');w.set('lv1',9);assert.equal(w.get('winner').textContent,'Strategy C wins');
w=load('checkpoint-quiz');const answers=[1,2,2,0,1,2,1,3];answers.forEach((a,i)=>w.radios.find(el=>el.name==='q'+i&&Number(el.value)===a).onchange());assert.equal(w.get('score').textContent,'8/8');assert.equal(w.get('progress').textContent,'8 of 8 answered');w.click('reset');assert.equal(w.get('score').textContent,'0/8');assert.equal(w.get('progress').textContent,'0 of 8 answered');
console.log('PASS: all six widgets — defaults, boundary cases, resets, score changes, answer reveals, and 8/8 quiz. Tested in Node with a simulated DOM; not a browser layout test.');
