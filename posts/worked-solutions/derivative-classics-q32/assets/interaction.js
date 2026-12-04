"use strict";const plots={"32":{"xmin":-0.25,"xmax":3,"ymin":-0.3,"ymax":8.2,"xticks":[-0.25,0.3333333333333333,1,2,3],"yticks":[0,2,4,6,8],"layers":[["G32","#147f80",3]],"label":"g(t)=(1+t²)|2−t|；标点随 t 改变","param":"t","min":-0.25,"max":3,"step":0.01,"default":1,"presets":[[-0.25,"t=−1/4"],[0.3333333333333333,"t=1/3"],[1,"t=1"],[2,"t=2"]]}};function safe(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;")}function value(kind,x,p){
 switch(kind){
 case"G30":return 2*Math.exp(x)-Math.log(x+1)-x;
 case"P30":return Math.log(p);
 case"H31":return Math.exp(x)*(Math.sin(x)-x);
 case"P31":return -p;
 case"ONE":return 1;
 case"G32":return(1+x*x)*Math.abs(2-x);
 case"G33":return x*x-Math.log(x)-.5;
 case"ZERO":return 0;
 case"E34":return Math.exp(x-p);
 case"S34":return Math.sin(x);
 }return 0;
}
function chart(q,p){
 const c=plots[q],x0=80,x1=759,y0=62,y1=304;
 const px=x=>x0+(x-c.xmin)/(c.xmax-c.xmin)*(x1-x0);
 const py=y=>y1-(y-c.ymin)/(c.ymax-c.ymin)*(y1-y0);
 let grid=c.yticks.map(t=>`<line x1="${x0}" x2="${x1}" y1="${py(t).toFixed(2)}" y2="${py(t).toFixed(2)}" stroke="#e4ece9"/><text x="67" y="${(py(t)+5).toFixed(2)}" font-size="13" fill="#5d7379" text-anchor="end">${Number(t.toFixed(2))}</text>`).join("");
 grid+=c.xticks.map(t=>`<line x1="${px(t).toFixed(2)}" x2="${px(t).toFixed(2)}" y1="${y0}" y2="${y1}" stroke="#edf1ef" stroke-dasharray="4 5"/><text x="${px(t).toFixed(2)}" y="329" font-size="13" fill="#5d7379" text-anchor="middle">${t===Math.PI/4?"π/4":t===Math.PI/2?"π/2":Math.abs(t-1/3)<1e-8?"1/3":Number(t.toFixed(2))}</text>`).join("");
 const series=c.layers.map(([k,col,w],j)=>{let d="";for(let i=0;i<=280;i++){const x=c.xmin+(c.xmax-c.xmin)*i/280,y=value(k,x,p);if(Number.isFinite(y)&&Number.isFinite(py(y)))d+=(d?" L":"M")+px(x).toFixed(2)+","+Math.max(-1000,Math.min(2000,py(y))).toFixed(2)}return `<path d="${d}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round"${k==="ONE"||k==="ZERO"||k.startsWith("P")?' stroke-dasharray="8 5"':""}/>`}).join("");
 let marks=[];
 if(q===30)marks=[[0,2,"最低点"]];
 if(q===31)marks=[[0,0,"原点"]];
 if(q===32)marks=[[1/3,value("G32",1/3,p),"局部极小"],[1,2,"局部极大"],[2,0,"尖点"],[p,value("G32",p,p),"当前"]];
 if(q===33)marks=[[1/Math.sqrt(2),Math.log(2)/2,"最小值"],[p,value("G33",p,p),"当前"]];
 if(q===34)marks=[[Math.PI/4,Math.SQRT1_2,"正弦点"],[Math.PI/4,value("E34",Math.PI/4,p),"指数点"]];
 let pts=marks.map(([x,y,t],i)=>`<circle cx="${px(x).toFixed(2)}" cy="${Math.max(-1000,Math.min(2000,py(y))).toFixed(2)}" r="${i===0?6:4.5}" fill="${i===0?"#d06d4d":"#147f80"}" stroke="white" stroke-width="1.5"/>`).join("");
 return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 388" role="img" aria-labelledby="viz-title-${q} viz-desc-${q}"><title id="viz-title-${q}">第${q}题函数专属图</title><desc id="viz-desc-${q}">${safe(c.label)}。坐标由公式数值采样生成，控制的参数为${c.param}。</desc><rect width="840" height="388" rx="18" fill="#eef6f2"/><rect x="80" y="62" width="679" height="242" rx="12" fill="#fff"/><defs><clipPath id="plot-clip-${q}"><rect x="80" y="62" width="679" height="242"/></clipPath></defs>${grid}<g clip-path="url(#plot-clip-${q})">${series}${pts}</g><text x="80" y="36" font-size="17" fill="#28454c" font-weight="650">${safe(c.label)}</text><text x="769" y="329" font-size="14" fill="#556c70">${q===32?"t":q===33?"a":"x"}</text><text x="80" y="367" font-size="14" fill="#617a7a">绿色为主函数／指数曲线；橙色为参数线／比较曲线；其余颜色表示边界参考</text></svg>`;
}
const q=32,range=document.getElementById("param"),out=document.getElementById("readout"),viz=document.getElementById("viz-output");function geometry(t){
 const xlo=-.62,xhi=3.62,ylo=-2,yhi=12,xp=x=>80+(x-xlo)/(xhi-xlo)*679,yp=y=>304-(y-ylo)/(yhi-ylo)*242;
 const curve=x=>x*(x-1)*(x-2),root1=(3-Math.sqrt(1+4*t))/2,root2=(3+Math.sqrt(1+4*t))/2;
 const path=(fn)=>Array.from({length:321},(_,i)=>{const x=xlo+(xhi-xlo)*i/320;return `${i?"L":"M"} ${xp(x).toFixed(2)} ${yp(fn(x)).toFixed(2)}`}).join(" ");
 const P=[root1,t*root1],Q=[root2,t*root2],O=[0,0];
 let points=[[...P,"P","#d06d4d"],[...Q,"Q","#147f80"],[...O,"O","#222f34"]];
 let marks=points.map(([x,y,lab,col])=>`<circle cx="${xp(x).toFixed(2)}" cy="${yp(y).toFixed(2)}" r="${lab==="O"?4:5.5}" fill="${col}" stroke="#fff" stroke-width="1.7"/><text x="${(xp(x)+8).toFixed(2)}" y="${(yp(y)-9).toFixed(2)}" font-size="15" font-weight="700" fill="${col}">${lab}</text>`).join("");
 return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 388" role="img" aria-label="三次曲线与斜率为 ${t.toFixed(3)} 的动直线及精确交点" ><title>第32题动直线与交点运动</title><desc>曲线 y=x(x−1)(x−2) 和直线 y=tx；除原点外的二次方程两根为 ${root1.toFixed(4)}、${root2.toFixed(4)}；当 t=2 时其中一根回到原点。</desc><rect width="840" height="388" rx="18" fill="#eef6f2"/><rect x="80" y="62" width="679" height="242" rx="10" fill="#fff"/><defs><clipPath id="geometryClip32"><rect x="80" y="62" width="679" height="242"/></clipPath></defs><line x1="80" x2="759" y1="${yp(0)}" y2="${yp(0)}" stroke="#abbab6"/><line x1="${xp(0)}" x2="${xp(0)}" y1="62" y2="304" stroke="#abbab6"/><g clip-path="url(#geometryClip32)"><path d="${path(curve)}" stroke="#3567a4" stroke-width="3" fill="none"/><path d="${path(x=>t*x)}" stroke="#ce6d49" stroke-width="2.7" fill="none"/><path d="M ${xp(0).toFixed(2)} ${yp(0).toFixed(2)} L ${xp(P[0]).toFixed(2)} ${yp(P[1]).toFixed(2)}" stroke="#d06d4d" stroke-width="4.5" opacity=".3"/><path d="M ${xp(0).toFixed(2)} ${yp(0).toFixed(2)} L ${xp(Q[0]).toFixed(2)} ${yp(Q[1]).toFixed(2)}" stroke="#147f80" stroke-width="4.5" opacity=".3"/>${marks}</g>${[-.5,0,1,2,3].map(x=>`<text x="${xp(x)}" y="327" text-anchor="middle" font-size="13" fill="#587179">${x}</text>`).join("")}<text x="90" y="36" font-size="18" fill="#28454c" font-weight="700">C: y=x(x−1)(x−2) · l: y=${t.toFixed(2)}x</text><text x="80" y="363" font-size="14" fill="#597178">P、Q 坐标由二次方程两根精确计算；红绿半透明线段表示 OP、OQ</text></svg>`;
}function refresh(){const p=Number(range.value);viz.innerHTML=chart(q,p);const x1=(3-Math.sqrt(1+4*p))/2,x2=(3+Math.sqrt(1+4*p))/2;document.getElementById("geom32").innerHTML=geometry(p);document.getElementById("geom-readout").textContent="x₁="+x1.toFixed(4)+"，x₂="+x2.toFixed(4)+"；x₁x₂="+(x1*x2).toFixed(4)+"=2−t；|OP|·|OQ|="+((1+p*p)*Math.abs(2-p)).toFixed(4);let t="";switch(q){case 30:t="ln m="+Math.log(p).toFixed(4)+"；G_min=2；"+(p<=Math.exp(2)+1e-5?"满足全部 x>−1":"在 x=0 失败");break;case 31:t="水平高度 −a="+(-p).toFixed(3)+"；"+(Number.isInteger(p)?(p>=0?"整数参数：一个零点":"整数参数：没有零点"):"非整数参数：零点个数需具体分析");break;case 32:t="g(t)="+value("G32",p,p).toFixed(5)+"；"+(Math.abs(p-2)<.0001?"t=2 为原点重合退化":"实根条件满足");break;case 33:t="G(a)="+value("G33",p,p).toFixed(5)+"；最小值 ln2/2≈"+(Math.log(2)/2).toFixed(5);break;case 34:{const s=Math.PI/4+Math.log(2)/2;t="临界 a*≈"+s.toFixed(5)+"；"+(Math.abs(p-s)<1e-6?"两曲线相切":p<s?"不等式恒成立":"在 x=π/4 处不成立");break}}out.textContent=t;document.getElementById("current-val").textContent=p.toFixed(4);}range.addEventListener("input",refresh);document.querySelectorAll("[data-value]").forEach(b=>b.addEventListener("click",()=>{range.value=b.dataset.value;refresh()}));refresh();
