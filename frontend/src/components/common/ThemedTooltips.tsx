import { useEffect, useState } from 'react';
import { createPortal } from 'react-dom';
export default function ThemedTooltips(){
 const [tip,setTip]=useState<{text:string;x:number;y:number}|null>(null);
 useEffect(()=>{let timer:number|undefined;let target:HTMLElement|null=null;let original='';
 const clear=()=>{window.clearTimeout(timer);setTip(null);if(target&&original&&!target.hasAttribute('title'))target.setAttribute('title',original);target=null;original='';};
 const over=(e:PointerEvent)=>{const el=(e.target as Element)?.closest<HTMLElement>('[title]');if(!el||el===target||target?.contains(e.target as Node))return;clear();target=el;original=el.title;if(!original)return;el.removeAttribute('title');timer=window.setTimeout(()=>{if(!target?.isConnected)return;const r=target.getBoundingClientRect();setTip({text:original,x:Math.max(8,Math.min(r.left,window.innerWidth-368)),y:r.bottom+38>window.innerHeight?Math.max(8,r.top-36):r.bottom+6});},450);};
 const out=(e:PointerEvent)=>{if(target&&!target.contains(e.relatedTarget as Node|null))clear();};
 document.addEventListener('pointerover',over);document.addEventListener('pointerout',out);document.addEventListener('pointerdown',clear);window.addEventListener('scroll',clear,true);window.addEventListener('resize',clear);return()=>{clear();document.removeEventListener('pointerover',over);document.removeEventListener('pointerout',out);document.removeEventListener('pointerdown',clear);window.removeEventListener('scroll',clear,true);window.removeEventListener('resize',clear);};},[]);
 return tip?createPortal(<div role="tooltip" className="studio-themed-tooltip" style={{left:tip.x,top:tip.y}}>{tip.text}</div>,document.body):null;
}
