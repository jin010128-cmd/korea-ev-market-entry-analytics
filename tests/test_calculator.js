// Optional Node.js logic test for offline UI calculator. Lightweight DOM stub;
// does not claim real-browser visual or interaction validation.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const html=fs.readFileSync(path.join(__dirname,'..','韩国新能源汽车市场进入与商业经营分析.html'),'utf8');
const payload=html.match(/<script type="application\/json" id="calc-data">([\s\S]*?)<\/script>/)[1];
const script=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
const ids=new Map();
class Element {
 constructor(tag='div'){this.tag=tag;this.children=[];this.dataset={};this.style={};this.value='';this.textContent='';this.handlers={};this.classList={toggle(){},remove(){}};}
 set value(v){this._value=String(v)}
 get value(){return this._value}
 set id(v){this._id=v;ids.set(v,this)}
 get id(){return this._id}
 append(...items){this.children.push(...items)}
 appendChild(item){this.children.push(item)}
 replaceChildren(...items){this.children=items}
 addEventListener(name,callback){this.handlers[name]=callback}
}
for(const id of ['inputs','calc-data','c_profit','c_notice','c_detail'])new Element().id=id;
ids.get('calc-data').textContent=payload;
const buttons=['Downside','Base','Upside'].map(s=>{let el=new Element('button');el.dataset.scenario=s;return el;});
const document={
 createElement(tag){return new Element(tag)},
 getElementById(id){return ids.get(id)||null},
 querySelectorAll(sel){return sel==='[data-scenario]'?buttons:[]}
};
vm.runInNewContext(script,{document,console});
function testScenario(s,want){buttons.find(x=>x.dataset.scenario===s).handlers.click();assert.equal(ids.get('c_profit').textContent,want);}
testScenario('Base','+2.99');testScenario('Downside','-2.73');testScenario('Upside','+16.73');testScenario('Base','+2.99');
ids.get('f_consumer_subsidy_mkrw').value='0';ids.get('f_consumer_subsidy_mkrw').handlers.input();assert.equal(ids.get('c_profit').textContent,'+2.99');
ids.get('f_msrp_mkrw').value='20';ids.get('f_msrp_mkrw').handlers.input();assert.match(ids.get('c_notice').textContent,/单车贡献非正/);
ids.get('f_msrp_mkrw').value='';ids.get('f_msrp_mkrw').handlers.input();assert.equal(ids.get('c_profit').textContent,'—');
ids.get('f_msrp_mkrw').value='39.9';ids.get('f_discount_mkrw').value='5.1';ids.get('f_discount_mkrw').handlers.input();assert.match(ids.get('c_profit').textContent,/^[-+]?\d/);
console.log('PASS: base/downside/upside; subsidy revenue invariance; negative margin; empty input; edited scenario. DOM stub only.');
