import { Children, isValidElement, useEffect, useRef, useState, type ReactNode } from 'react';
import { createPortal } from 'react-dom';
import { ChevronDown, Check } from 'lucide-react';

type Props = { value: string | number; onChange: (e: {target:{value:string}})=>void; children: ReactNode; className?: string; 'aria-label'?: string };
export default function ThemedSelect(p: Props) {
  const options = Children.toArray(p.children).filter(isValidElement).map(el => { const props = el.props as {value:string|number; children:ReactNode}; return {value:String(props.value), label:props.children}; });
  const [open,setOpen]=useState(false); const [active,setActive]=useState(0);
  const [rect,setRect]=useState({left:0,top:0,width:0,maxHeight:240});
  const trigger=useRef<HTMLButtonElement>(null); const menu=useRef<HTMLDivElement>(null);
  const selected=options.findIndex(o=>o.value===String(p.value));
  function show(){ const r=trigger.current!.getBoundingClientRect(); const below=window.innerHeight-r.bottom-14; const above=r.top-14; const height=Math.min(240,options.length*34+8); const up=below<height&&above>below; const maxHeight=Math.max(32,Math.min(height,up?above:below)); setRect({left:Math.max(8,Math.min(r.left,window.innerWidth-Math.max(r.width,160)-8)),top:up?r.top-6-maxHeight:r.bottom+6,width:Math.max(r.width,160),maxHeight});setActive(Math.max(0,selected));setOpen(true); }
  function choose(i:number){if(options[i])p.onChange({target:{value:options[i].value}});setOpen(false);trigger.current?.focus();}
  useEffect(()=>{if(!open)return; const close=(e:PointerEvent)=>{if(!trigger.current?.contains(e.target as Node)&&!menu.current?.contains(e.target as Node))setOpen(false);}; const hide=()=>setOpen(false);document.addEventListener('pointerdown',close);window.addEventListener('resize',hide);window.addEventListener('scroll',hide,true);return()=>{document.removeEventListener('pointerdown',close);window.removeEventListener('resize',hide);window.removeEventListener('scroll',hide,true);};},[open]);
  return <><button type="button" ref={trigger} className={`${p.className||''} studio-select-trigger`} aria-label={p['aria-label']} aria-haspopup="listbox" aria-expanded={open} onClick={()=>open?setOpen(false):show()} onKeyDown={e=>{if(e.key==='Escape'){setOpen(false);return;}if(e.key==='Tab'){setOpen(false);return;}if(['ArrowDown','ArrowUp','Enter',' '].includes(e.key)){e.preventDefault();if(!open)show();else if(e.key==='Enter'||e.key===' ')choose(active);else setActive(i=>Math.max(0,Math.min(options.length-1,i+(e.key==='ArrowDown'?1:-1))));}}}><span>{options[selected]?.label}</span><ChevronDown size={14}/></button>{open&&createPortal(<div ref={menu} role="listbox" className="studio-select-menu" style={{...rect,position:'fixed'}} onWheel={e=>e.stopPropagation()}>{options.map((o,i)=><div key={o.value} role="option" aria-selected={i===selected} className={`studio-select-option ${i===active?'is-hover':''} ${i===selected?'is-selected':''}`} onMouseEnter={()=>setActive(i)} onMouseDown={e=>e.preventDefault()} onClick={()=>choose(i)}><span>{o.label}</span>{i===selected&&<Check size={13}/>}</div>)}</div>,document.body)}</>;
}
