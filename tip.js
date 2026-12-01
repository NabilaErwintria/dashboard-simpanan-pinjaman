(function(){const $=s=>document.querySelector(s);const t0=document.createElement("div");t0.id="tip";t0.setAttribute("role","tooltip");document.body.appendChild(t0);
const tip=$("#tip");let cur=null;
const hide=()=>{tip.style.display="none";cur=null},
 show=(t,x,y,up)=>{tip.textContent=t.dataset.tip;tip.style.display="block";const w=tip.offsetWidth,h=tip.offsetHeight;tip.style.left=Math.max(8,Math.min(x,innerWidth-w-8))+"px";tip.style.top=Math.max(8,up?y-h-24:(y+h>innerHeight?y-h-28:y))+"px"},
 at=e=>{const el=document.elementFromPoint(e.clientX,e.clientY);return el&&el.closest("[data-tip]")};
document.addEventListener("pointermove",e=>{
 if(e.pointerType==="mouse"){const t=e.target.closest&&e.target.closest("[data-tip]");t?show(t,e.clientX+14,e.clientY+16):hide()}
 else if(e.buttons){const t=at(e);if(t){cur=t;show(t,e.clientX-24,e.clientY,1)}}});
document.addEventListener("pointerdown",e=>{if(e.pointerType==="mouse")return;const t=at(e);if(t&&t!==cur){cur=t;show(t,e.clientX-24,e.clientY,1)}else hide()});
document.documentElement.addEventListener("mouseleave",hide);
document.addEventListener("focusin",e=>{const t=e.target.closest("[data-tip]");if(t){const r=t.getBoundingClientRect();show(t,r.left,r.bottom+6)}});
document.addEventListener("focusout",hide);
document.addEventListener("scroll",hide,true);
})();