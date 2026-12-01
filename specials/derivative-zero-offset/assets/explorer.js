(()=>{'use strict';
const configs={
 core:{a:1,range:[.04,3.5],domain:[.001,1,14],fn:(x,p)=>Math.log(p*x)-x,find:(p)=>[root(x=>Math.log(p*x)-x,.000001,1),root(x=>Math.log(p*x)-x,1,15)]},
 product:{a:1,range:[.02,5.1],domain:[.001,1,50],fn:(x,p)=>x*Math.exp(-x)-p,find:(p)=>[root(x=>x*Math.exp(-x)-p,.000001,1),root(x=>x*Math.exp(-x)-p,1,50)]},
 quadratic:{a:Math.SQRT1_2,range:[.18,1.45],domain:[.000001,Math.SQRT1_2,4],fn:(x,p)=>Math.log(x)-x*x+p,find:(p)=>[root(x=>Math.log(x)-x*x+p,.000001,Math.SQRT1_2),root(x=>Math.log(x)-x*x+p,Math.SQRT1_2,4)]},
 convex:{a:0,range:[-3.15,3.15],domain:[-10,0,10],fn:(x,p)=>Math.exp(x)-x-p,find:(p)=>[root(x=>Math.exp(x)-x-p,-10,0),root(x=>Math.exp(x)-x-p,0,10)]}
};
function root(f,a,b){let fa=f(a),fb=f(b);if(fa*fb>0)return NaN;for(let i=0;i<90;i++){const m=(a+b)/2,v=f(m);if(fa*v<=0){b=m;fb=v}else{a=m;fa=v}}return (a+b)/2}
function plot(config,p,roots){const W=760,H=366,pad={l:56,r:22,t:18,b:58},[xmin,xmax]=config.range,ys=[];for(let i=0;i<=250;i++)ys.push(config.fn(xmin+(xmax-xmin)*i/250,p));const min=Math.min(0,...ys.filter(Number.isFinite)),max=Math.max(0,...ys.filter(Number.isFinite));const span=Math.max(.2,max-min),ymin=min-.14*span,ymax=max+.14*span;
const X=x=>pad.l+(x-xmin)/(xmax-xmin)*(W-pad.l-pad.r),Y=y=>pad.t+(ymax-y)/(ymax-ymin)*(H-pad.t-pad.b),path=ys.map((y,i)=>(i?'L':'M')+X(xmin+(xmax-xmin)*i/250).toFixed(2)+' '+Y(y).toFixed(2)).join(' '),[x1,x2]=roots,mirror=2*config.a-x1;
const line=(x,color,dash)=>'<line x1="'+X(x)+'" x2="'+X(x)+'" y1="'+pad.t+'" y2="'+(H-pad.b)+'" stroke="'+color+'" stroke-width="1.6" stroke-dasharray="'+dash+'"/>';
const dot=(x,y,col)=>'<circle cx="'+X(x)+'" cy="'+Y(y)+'" r="5.5" fill="'+col+'" stroke="#fff" stroke-width="2"/>';
const label=(x,y,s,col,dy)=>'<text x="'+X(x)+'" y="'+(Y(y)+dy)+'" text-anchor="middle" fill="'+col+'" font-size="15" font-weight="650">'+s+'</text>';
return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 366" role="img" aria-label="参数变化后的函数曲线与两个零点、极值点和反射点"><rect x="0" y="0" width="760" height="366" rx="12" fill="#fcfefd"/><defs><clipPath id="plot-clipped"><rect x="'+pad.l+'" y="'+pad.t+'" width="'+(W-pad.l-pad.r)+'" height="'+(H-pad.t-pad.b)+'"/></clipPath></defs><g clip-path="url(#plot-clipped)"><line x1="'+pad.l+'" x2="'+(W-pad.r)+'" y1="'+Y(0)+'" y2="'+Y(0)+'" stroke="#a7b8b8" stroke-width="1.5"/>'+line(config.a,'#087a80','5 6')+line(mirror,'#ca694a','3 6')+'<path d="'+path+'" stroke="#2768b0" stroke-width="3.5" fill="none"/>'+dot(x1,0,'#087a80')+dot(x2,0,'#087a80')+dot(mirror,config.fn(mirror,p),'#ca694a')+'</g>'+label(x1,0,'x₁','#087a80',25)+label(x2,0,'x₂','#087a80',25)+label(config.a,ymax-.03*span,'a','#087a80',12)+label(mirror,config.fn(mirror,p),'镜像','#ca694a',-13)+'<text x="62" y="351" font-size="14" fill="#576a70">青色：两个零点与极值轴　　橙色：2a−x₁ 的函数值</text></svg>';
}
document.querySelectorAll('[data-explorer]').forEach(rootEl=>{const kind=rootEl.dataset.kind,c=configs[kind],slider=rootEl.querySelector('input[type="range"]'),ptext=rootEl.querySelector('[data-parameter]'),x1el=rootEl.querySelector('[data-x1]'),x2el=rootEl.querySelector('[data-x2]'),sumel=rootEl.querySelector('[data-sum]'),mount=rootEl.querySelector('[data-dynamic-plot]');if(!c||!slider||!mount)return;
function update(){const p=Number(slider.value),r=c.find(p),sum=r[0]+r[1];if(!r.every(Number.isFinite))return;ptext.textContent=p.toFixed(3);x1el.textContent=r[0].toFixed(5);x2el.textContent=r[1].toFixed(5);sumel.textContent=sum.toFixed(5);mount.innerHTML=plot(c,p,r)}
slider.addEventListener('input',update);update();
});
})();

