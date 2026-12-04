(()=>{"use strict";
const f={x2:x=>x*x,exp:x=>Math.exp(x),sin:x=>Math.sin(x),abs:x=>Math.abs(x),rolle:x=>1-x*x,osc:x=>x===0?0:x*Math.sin(1/x),flat:x=>x===0?0:Math.exp(-1/x**2),rational:x=>1/(1+x*x),recipsmooth:x=>1/(1+x)**2,sinc:x=>x===0?1:Math.sin(x)/x,gauss:x=>Math.exp(-x*x),gamma:x=>x*Math.exp(-x),logistic:x=>1/(1+4*Math.exp(-x)),xpower:x=>Math.max(0,x)**5};
for(const wrap of document.querySelectorAll("[data-graph-probe]")){
const fn=f[wrap.dataset.fn]||f.x2,svg=wrap.querySelector("svg"),dot=svg?.querySelector("[data-probe]"),range=wrap.querySelector("input[type=range]"),out=wrap.querySelector("output");
if(!fn||!dot||!range||!out)continue;
const X=x=>85+(x-Number(wrap.dataset.xmin))/(Number(wrap.dataset.xmax)-Number(wrap.dataset.xmin))*610;
const Y=y=>274-(y-Number(wrap.dataset.ymin))/(Number(wrap.dataset.ymax)-Number(wrap.dataset.ymin))*222;
const update=()=>{const x=Number(range.value),y=fn(x);dot.setAttribute("cx",X(x).toFixed(2));dot.setAttribute("cy",Y(y).toFixed(2));out.textContent="x = "+x.toFixed(2)+"；f(x) = "+y.toFixed(5)};
range.addEventListener("input",update);update();
}
})();
(()=>{"use strict";
const seq=document.querySelector("[data-sequence-probe]");if(seq){
const input=seq.querySelector("input"),out=seq.querySelector("output"),dot=seq.querySelector("[data-seq-point]");
const calc=n=>2*(1-Math.pow(.5,n)),vals=Array.from({length:14},(_,i)=>calc(i+1)),ymin=-.15,ymax=Math.max(...vals)+.35;
const update=()=>{const n=Number(input.value),s=calc(n);dot.setAttribute("cx",(95+(n-1)/13*590).toFixed(2));dot.setAttribute("cy",(273-(s-ymin)/(ymax-ymin)*210).toFixed(2));out.textContent="n="+n+"；Sₙ="+s.toFixed(5)};input.addEventListener("input",update);update();}
const power=document.querySelector("[data-power-experiment]");if(power){
const input=power.querySelector("input"),out=power.querySelector("output"),p=power.querySelector("[data-power-path]");
const update=()=>{const n=Number(input.value),d=[];for(let i=0;i<=100;i++){const x=i/100,y=x**n;d.push((i?"L":"M")+(85+x/1.05*610).toFixed(2)+" "+(274-(y+.12)/1.32*222).toFixed(2))}p.setAttribute("d",d.join(" "));out.textContent="n="+n+"；fₙ(0.8)="+Math.pow(.8,n).toFixed(5)};input.addEventListener("input",update);update();}
const grad=document.querySelector("[data-gradient-experiment]");if(grad){
const input=grad.querySelector("input"),out=grad.querySelector("output"),l=grad.querySelector("[data-direction]"),c=grad.querySelector("[data-direction-end]");
const update=()=>{const a=Number(input.value)*Math.PI/180,x=370+76*Math.cos(a),y=166-76*Math.sin(a);
l.setAttribute("x2",x.toFixed(2));l.setAttribute("y2",y.toFixed(2));c.setAttribute("cx",x.toFixed(2));c.setAttribute("cy",y.toFixed(2));
out.textContent="θ="+input.value+"°；Dᵥf="+(2*Math.cos(a)+4*Math.sin(a)).toFixed(4)};input.addEventListener("input",update);update();}
const polar=document.querySelector("[data-polar-experiment]");if(polar){
const input=polar.querySelector("input"),out=polar.querySelector("output"),p=polar.querySelector("[data-polar-marker]");
const update=()=>{const r=Number(input.value);p.setAttribute("cx",(380+32*r*Math.cos(.67)).toFixed(2));p.setAttribute("cy",(165-32*r*Math.sin(.67)).toFixed(2));out.textContent="r="+r.toFixed(1)+"；|det J|="+r.toFixed(1)};input.addEventListener("input",update);update();}
})();
