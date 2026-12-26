// Test the actual widget scripts with a minimal DOM stub; no browser or packages needed.
// This verifies logic and event behavior, not visual layout or browser compatibility.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const base=path.resolve(__dirname,'../source/_static/interactive/module-1.1');
class Element {
 constructor(tag='div'){this.tag=tag;this.value='';this.max='';this.checked=false;this.disabled=false;this.textContent='';this.className='';this.children=[];this.style={};this.handlers={};}
 addEventListener(type,cb){this.handlers[type]=cb;}
 fire(type){this.handlers[type]?.({target:this});}
 append(...nodes){this.children.push(...nodes);}
 replaceChildren(...nodes){this.children=nodes;}
 querySelectorAll(tag){const out=[];for(const c of this.children){if(c.tag===tag)out.push(c);out.push(...c.querySelectorAll(tag));}return out;}
}
function load(file,initial){
 const nodes={};const get=id=>nodes[id]??=(new Element());
 for(const [id,v] of Object.entries(initial))Object.assign(get(id),v);
 const source=fs.readFileSync(path.join(base,file),'utf8').match(/<script>([\s\S]*?)<\/script>/)[1];
 const ctx={document:{getElementById:get,createElement:t=>new Element(t)},console};vm.createContext(ctx);vm.runInContext(source,ctx,{filename:file});return get;
}
const a=load('score-calculator.html',{course:{value:'8'},count:{value:'8',max:'8'},goal:{checked:true,disabled:true},time:{value:'158.16'}});
assert.equal(a('score').textContent,'162.01');
for(const [n,t,expected] of [[10,200.81,'172.98'],[12,223.72,'188.14']]){
 a('course').value=String(n);a('course').fire('change');a('time').value=String(t);a('time').fire('input');assert.equal(a('score').textContent,expected);
}
a('reset').fire('click');a('count').value='7';a('count').fire('input');a('goal').checked=false;a('goal').fire('input');assert.equal(a('score').textContent,'103.10');
a('goal').checked=true;a('goal').fire('input');assert.equal(a('score').textContent,'147.28');
a('reset').fire('click');assert.equal(a('score').textContent,'162.01');
const q=load('checkpoint-quiz.html',{});
for(const i of [1,1,0,2,1,2]){q('questions').querySelectorAll('input')[i].fire('change');q('next').fire('click');assert.ok(q('feedback').textContent.startsWith('Correct.'));q('next').fire('click');}
assert.ok(q('feedback').textContent.includes('6 / 6'));
q('reset').fire('click');assert.ok(q('progress').textContent.startsWith('Question 1'));
console.log('Widget logic passed: W12 scores, incomplete and lower-grade-complete cases, resets, all six quiz responses and restart.');
