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