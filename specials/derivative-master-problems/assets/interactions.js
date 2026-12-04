(function interactionRuntime(){
'use strict';
const $=(s,p=document)=>p.querySelector(s),$$=(s,p=document)=>[...p.querySelectorAll(s)];
const E=Math.E,L=Math.log,lo=3.5,hi=7.5-3*L(3);
const f=x=>4*x-x*x/2-3*L(x),F=(x,k)=>x-1-L(x)-k*(x-1)*(x-1)/x;
const h=x=>L(x)/x,G=(t,a)=>L(t)+a/t-1;
function bisect(fun,a,b){let fa=fun(a),fb=fun(b);if(!Number.isFinite(fa)||!Number.isFinite(fb)||fa*fb>0)return NaN;
for(let i=0;i<75;i++){const m=(a+b)/2,fm=fun(m);if(fa*fm<=0){b=m;fb=fm}else{a=m;fa=fm}}return(a+b)/2}
const n=x=>Number.isFinite(x)?x.toFixed(3):'—';
function base(xmin,xmax,ymin,ymax,xticks,yticks){
const left=66,right=742,top=22,bottom=344;
const px=x=>left+(x-xmin)/(xmax-xmin)*(right-left),py=y=>bottom-(y-ymin)/(ymax-ymin)*(bottom-top);
let st='<rect width="780" height="390" rx="14" fill="#fff"/>';
for(const y of yticks)st+=`<line x1="${left}" y1="${py(y)}" x2="${right}" y2="${py(y)}" stroke="#e1ebe8" stroke-dasharray="3 5"/><text x="${left-12}" y="${py(y)+5}" text-anchor="end" font-size="13" fill="#587078">${y}</text>`;
for(const x of xticks)st+=`<line x1="${px(x)}" y1="${top}" x2="${px(x)}" y2="${bottom}" stroke="#ecf1ef"/><text x="${px(x)}" y="${bottom+24}" text-anchor="middle" font-size="13" fill="#587078">${x}</text>`;
st+=`<rect x="${left}" y="${top}" width="${right-left}" height="${bottom-top}" fill="none" stroke="#a6bab6"/><text x="752" y="368" font-size="13" fill="#587078">x</text>`;
return{st,px,py,top,bottom,left,right,xmin,xmax,ymin,ymax}
}
function curve(b,fun,color='#2768b0'){let d='',drawing=false;for(let i=0;i<=320;i++){const x=b.xmin+i*(b.xmax-b.xmin)/320,y=fun(x),visible=Number.isFinite(y)&&y>=b.ymin&&y<=b.ymax;if(visible){d+=(drawing?'L':'M')+b.px(x).toFixed(2)+','+b.py(y).toFixed(2)+' ';drawing=true}else drawing=false}return`<path d="${d}" fill="none" stroke="${color}" stroke-width="3.2" stroke-linecap="round"/>`}
function line(b,y,color='#cf7650'){return y>=b.ymin&&y<=b.ymax?`<line x1="${b.left}" y1="${b.py(y)}" x2="${b.right}" y2="${b.py(y)}" stroke="${color}" stroke-width="2.4" stroke-dasharray="8 5"/>`:''}
function dot(b,x,y,r=6,color='#cf7650'){return Number.isFinite(x)&&x>=b.xmin&&x<=b.xmax&&y>=b.ymin&&y<=b.ymax?`<circle cx="${b.px(x)}" cy="${b.py(y)}" r="${r}" fill="${color}" stroke="#fff" stroke-width="2"/>`:''}
function svg(content,title,desc){return`<title>${title}</title><desc>${desc}</desc>${content}`}
function render(kind,value){
let b,s='',msg='';
if(kind==='roots'){
b=base(.15,6.2,0,6.55,[1,2,3,4,5,6],[1,2,3,4,5,6]);const m=value;
s=b.st+curve(b,f)+line(b,m)+dot(b,1,lo,5,'#2768b0')+dot(b,3,hi,5,'#2768b0');
let roots=[];
if(m>lo+1e-7)roots.push(bisect(x=>f(x)-m,.07,1));else if(Math.abs(m-lo)<1e-7)roots.push(1);
if(m>lo+1e-7&&m<hi-1e-7)roots.push(bisect(x=>f(x)-m,1,3));
if(m<hi-1e-7)roots.push(bisect(x=>f(x)-m,3,8));else if(Math.abs(m-hi)<1e-7)roots.push(3);
roots=roots.filter((r,i)=>Number.isFinite(r)&&roots.findIndex(z=>Math.abs(z-r)<1e-6)===i);
for(const r of roots)s+=dot(b,r,m);
s+=`<text x="${b.px(1)+12}" y="${b.py(lo)+25}" font-size="13" fill="#2768b0">极小值 3.5</text><text x="${b.px(3)+12}" y="${b.py(hi)-14}" font-size="13" fill="#2768b0">极大值 4.204…</text>`;
msg=`m=${n(m)}；不同正实根 ${roots.length} 个`;return{svg:svg(s,'方程的零点个数','横线 y=m 与蓝色函数曲线的交点代表正实根，两个极值决定根数变化。'),msg};
}
if(kind==='optimal'){
const k=value;b=base(1,4.4,-.68,1.58,[1,2,3,4],[-.5,0,.5,1,1.5]);
s=b.st+line(b,0,'#90aaa5')+curve(b,x=>F(x,k))+dot(b,1,0);
msg=`k=${n(k)}；Fₖ(1)=Fₖ′(1)=0；Fₖ″(1)=${n(1-2*k)}${k<=.5?' ≥ 0':' < 0'}`;
return{svg:svg(s,'最优常数的二阶判别','比较参数 k 调整时函数在 x=1 右侧的变化；超过 1/2 后在起点右侧下降到负值。'),msg};
}
if(kind==='double'){
const t=value,a=L(t)/(t-1),c=t*a,sum=a+c,product=a*c;
b=base(0,3.2,0,2.5,[0,1,2,3],[0,1,2]);
s=b.st+`<line x1="${b.px(0)}" y1="${b.py(1.25)}" x2="${b.px(3.2)}" y2="${b.py(1.25)}" stroke="#7c9996" stroke-width="3"/><line x1="${b.px(1)}" y1="${b.py(.97)}" x2="${b.px(1)}" y2="${b.py(1.53)}" stroke="#735da7" stroke-width="2" stroke-dasharray="4 4"/>`+dot(b,a,1.25,8,'#2768b0')+dot(b,c,1.25,8,'#cf7650')+`<text x="${b.px(a)}" y="${b.py(1.6)}" text-anchor="middle" font-size="16" fill="#2768b0">α</text><text x="${b.px(c)}" y="${b.py(1.6)}" text-anchor="middle" font-size="16" fill="#cf7650">β</text><text x="${b.px(1)}" y="${b.py(.8)}" text-anchor="middle" font-size="14" fill="#735da7">1</text>`;
msg=`t=${n(t)}；α=${n(a)}，β=${n(c)}；α+β=${n(sum)}>2；αβ=${n(product)}<1`;
return{svg:svg(s,'两根在一的两侧','数轴上蓝点 α 小于一，橙点 β 大于一；随比值 t 改变，两根仍满足和大于二、积小于一。'),msg};
}
if(kind==='exchange'){
const a=value,m=h(a);b=base(.45,10,-1.4,.48,[1,2,4,6,8,10],[-1,-.5,0,.2,.4]);s=b.st+curve(b,h)+line(b,m)+dot(b,E,1/E,6,'#2768b0')+dot(b,a,m,7,'#cf7650')+`<text x="${b.px(E)+10}" y="${b.py(1/E)-14}" font-size="14" fill="#2768b0">e, 1/e</text>`;
const count=a<=1?1:Math.abs(a-E)<1e-7?1:2;
msg=`a=${n(a)}，ln(a)/a=${n(m)}；不同正实根 ${count} 个（其中 x=a）`;
return{svg:svg(s,'指数方程取对数后的水平线判别','曲线 ln(x)/x 在 e 处取最大值，橙色水平线的高度由参数 a 决定。'),msg};
}
if(kind==='tangent'){
const a=2,y=value,min=L(a);b=base(.28,9,-1.55,2.4,[1,2,4,6,8],[-1,0,1,2]);s=b.st+curve(b,L)+dot(b,a,y,8,'#cf7650')+`<text x="${b.px(a)+12}" y="${b.py(y)-11}" fill="#cf7650" font-size="14">P(2,b)</text>`;
let roots=[];
if(Math.abs(y-min)<1e-7){roots=[a]}else if(y>min){roots.push(bisect(t=>G(t,a)-y,.06,a));let rt=a*2;while(G(rt,a)<y&&rt<1e7)rt*=2;roots.push(bisect(t=>G(t,a)-y,a,rt))}
roots=roots.filter(Number.isFinite);
for(const t of roots){s+=`<line x1="${b.px(b.xmin)}" y1="${b.py(L(t)+(b.xmin-t)/t)}" x2="${b.px(b.xmax)}" y2="${b.py(L(t)+(b.xmax-t)/t)}" stroke="#735da7" stroke-width="2.1" stroke-dasharray="6 4"/>`+dot(b,t,L(t),6,'#735da7')}
msg=`b=${n(y)}，ln 2=${n(min)}；可作不同切线 ${roots.length} 条`;
return{svg:svg(s,'经过固定点的曲线切线','紫色直线是满足切点参数方程的切线，橙色点是固定横坐标为二的外点。'),msg};
}
return{svg:'',msg:''}
}
$$('[data-interactive]').forEach(panel=>{
const kind=panel.dataset.interactive,input=$('input[type=range]',panel),chart=$('svg[data-chart]',panel),readout=$('[data-readout]',panel),fallback=$('[data-static-fallback]',panel);
if(!input||!chart||!readout)return;
function draw(){const result=render(kind,Number(input.value));chart.innerHTML=result.svg;readout.textContent=result.msg;chart.removeAttribute('hidden');if(fallback)fallback.hidden=true}
input.addEventListener('input',draw);
$$('button[data-value]',panel).forEach(btn=>btn.addEventListener('click',()=>{input.value=btn.dataset.value;draw();input.focus()}));
draw();
});
})();