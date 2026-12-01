"use strict";
const plotSpec=function plotSpec(n,p){
 if(n===20){const f=x=>x*x*x-p*x+p;return {xmin:0,xmax:2,curves:[["fₐ(x)",f,"#147f80",false]],levels:[["最大值",Math.max(p,8-p),"#d07e51"]],dots:[{x:0,y:p},{x:2,y:8-p}],diagnosis:`a=${p.toFixed(2)}：f(0)=${p.toFixed(2)}，f(2)=${(8-p).toFixed(2)}，最大值为 ${Math.max(p,8-p).toFixed(2)}`};}
 if(n===21){const f=x=>4+p*(x-1/x-2*Math.log(x))/((x-1)**3);return {xmin:1.01,xmax:2.5,curves:[["φ(t)/(t−1)³",f,"#147f80",false]],levels:[["零线",0,"#d07e51"]],dots:[],diagnosis:p>=-12?`a=${p}：归一化差值对全部 t>1 为正，原不等式恒成立`:`a=${p}：靠近 t=1 存在负值，因而有合法反例`};}
 if(n===22){const R=x=>4*((1+x)*Math.log1p(x)-x)/x**2;return {xmin:.04,xmax:10,curves:[["R(x)",R,"#147f80",false],["y=t",x=>p,"#d07e51",true]],levels:[],dots:[],diagnosis:p>0&&p<2?`t=${p.toFixed(2)}：水平线与 R 有唯一交点，对应唯一极小值点`:`t=${p.toFixed(2)}：在全部正半轴没有变号零点`};}
 if(n===23){const f=x=>Math.exp(x)-p*x-1;return {xmin:0,xmax:2.5,curves:[["fₐ(x)",f,"#147f80",false]],levels:[["零线",0,"#d07e51"]],dots:[{x:0,y:0}],diagnosis:p<=1?`a=${p.toFixed(2)}：x≥0 上 f(x)≥0 恒成立`:`a=${p.toFixed(2)}：0 右侧存在 f(x)<0 的区间`};}
 const f=x=>p*x*Math.log(x)-x**p+1;return {xmin:1,xmax:1.8,curves:[["fₐ(x)",f,"#147f80",false]],levels:[["零线",0,"#d07e51"]],dots:[{x:1,y:0}],diagnosis:p>=2?`a=${p.toFixed(2)}：全部 x>1 都满足 f(x)<0`:`a=${p.toFixed(2)}：靠近 x=1 的右侧存在 f(x)>0`};
};
const escapeHTML=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
const svgGraph=function svgGraph(n,p){
 const S=plotSpec(n,p),W=840,H=388,xleft=76,xright=759,ytop=62,ybottom=308;
 const all=[];
 for(const c of S.curves)for(let i=0;i<=180;i++){let x=S.xmin+(S.xmax-S.xmin)*i/180,v=c[1](x);if(Number.isFinite(v))all.push(v);}
 for(const l of S.levels)all.push(l[1]);
 for(const d of S.dots)all.push(d.y);
 all.sort((a,b)=>a-b);let low=all[0],high=all[all.length-1],spread=high-low;
 if(spread<.06){low-=.06;high+=.06}else{low-=spread*.14;high+=spread*.14}
 if(n===24){low=Math.min(low,-.07);high=Math.max(high,.03);}
 const X=x=>xleft+(x-S.xmin)/(S.xmax-S.xmin)*(xright-xleft);
 const Y=y=>ybottom-(y-low)/(high-low)*(ybottom-ytop);
 let guides="",labels="";
 for(let j=0;j<=4;j++){let v=low+(high-low)*j/4,cy=Y(v);guides+=`<path d="M${xleft} ${cy.toFixed(1)}H${xright}" stroke="#dfece7"/>`;labels+=`<text x="65" y="${(cy+4).toFixed(1)}" text-anchor="end" fill="#66828a" font-size="12">${v.toFixed(2)}</text>`}
 for(let j=0;j<=5;j++){let x=S.xmin+(S.xmax-S.xmin)*j/5,cx=X(x);guides+=`<path d="M${cx.toFixed(1)} ${ytop}V${ybottom}" stroke="#eef3f1" stroke-dasharray="4 5"/>`;labels+=`<text x="${cx.toFixed(1)}" y="331" text-anchor="middle" fill="#66828a" font-size="12">${x.toFixed(n===20?1:2)}</text>`}
 const curves=S.curves.map(c=>{let d="";for(let i=0;i<=400;i++){const x=S.xmin+(S.xmax-S.xmin)*i/400,v=c[1](x);if(!Number.isFinite(v))continue;d+=`${d?"L":"M"}${X(x).toFixed(2)} ${Y(v).toFixed(2)} `}return `<path d="${d}" fill="none" stroke="${c[2]}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"${c[3]?' stroke-dasharray="9 7"':""}/>`}).join("");
 const levels=S.levels.map(l=>`<path d="M${xleft} ${Y(l[1]).toFixed(2)}H${xright}" stroke="${l[2]}" stroke-width="2" stroke-dasharray="8 6"/>`).join("");
 const dots=S.dots.map(d=>`<circle cx="${X(d.x).toFixed(2)}" cy="${Y(d.y).toFixed(2)}" r="6.5" fill="#c37a4c" stroke="#fff" stroke-width="2"/>`).join("");
 const legend=S.curves.map((c,i)=>`<path d="M${108+i*245} 358h25" stroke="${c[2]}" stroke-width="4"${c[3]?' stroke-dasharray="8 5"':""}/><text x="${141+i*245}" y="363" fill="#476a72" font-size="14">${escapeHTML(c[0])}</text>`).join("");
 return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${escapeHTML(S.diagnosis)}"><title>第${n}题函数参数图</title><desc>${escapeHTML(S.diagnosis)}，曲线根据函数表达式数值采样，严格论证在正文。</desc><rect width="${W}" height="${H}" rx="18" fill="#eff8f5"/><rect x="${xleft}" y="${ytop}" width="${xright-xleft}" height="${ybottom-ytop}" rx="10" fill="#fff"/><defs><clipPath id="clip-${n}"><rect x="${xleft}" y="${ytop}" width="${xright-xleft}" height="${ybottom-ytop}"/></clipPath></defs>${guides}${labels}<g clip-path="url(#clip-${n})">${levels}${curves}${dots}</g><text x="24" y="33" fill="#295158" font-size="17" font-weight="700">${escapeHTML(S.diagnosis)}</text><text x="773" y="328" fill="#64818a" font-size="14">x</text>${legend}</svg>`;
};
(()=>{const slider=document.getElementById("parameter"),figure=document.getElementById("interactive-plot"),readout=document.getElementById("readout"),note=document.getElementById("diagnosis");if(!slider||!figure)return;const update=()=>{let p=Number(slider.value);if(!Number.isFinite(p))return;let s=plotSpec(24,p);figure.innerHTML=svgGraph(24,p)+"<figcaption>"+escapeHTML(s.diagnosis)+"。图像用于观察；严格结论由正文证明。</figcaption>";readout.textContent="当前参数 "+p.toFixed(2);note.textContent=s.diagnosis;};slider.addEventListener("input",update);document.querySelectorAll("[data-set]").forEach(b=>b.addEventListener("click",()=>{slider.value=b.dataset.set;update()}));update();})();
