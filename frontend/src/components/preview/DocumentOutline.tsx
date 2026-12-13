import { useEffect, useState } from 'react';
import type { RefObject } from 'react';

type Entry={id:string;label:string;level:number;element:HTMLElement};
export function DocumentOutline({rootRef,content}:{rootRef:RefObject<HTMLDivElement|null>;content:string}) {
  const [entries,setEntries]=useState<Entry[]>([]);
  const [active,setActive]=useState('');
  useEffect(()=>{
    const root=rootRef.current;if(!root)return;
    let headings:Entry[]=[];
    const updateActive=()=>{
      const top=root.getBoundingClientRect().top+35;
      let current=headings[0];
      for(const h of headings){if(h.element.getBoundingClientRect().top<=top)current=h;else break;}
      setActive(current?.id || '');
    };
    const refresh=()=>{
      headings=Array.from(root.querySelectorAll<HTMLElement>('h1[id],h2[id],h3[id],h4[id],h5[id],h6[id]')).map(element=>({id:element.id,label:element.textContent || element.id,level:Number(element.tagName[1]),element}));
      setEntries(headings);updateActive();
    };
    refresh();const observer=new MutationObserver(refresh);observer.observe(root,{childList:true,subtree:true,characterData:true});
    root.addEventListener('scroll',updateActive,{passive:true});
    return ()=>{observer.disconnect();root.removeEventListener('scroll',updateActive);};
  },[rootRef,content]);
  const min=Math.min(...entries.map(e=>e.level));
  return <aside className="studio-outline" aria-label="Document outline"><div className="studio-outline-title">OUTLINE</div>{!entries.length && <p>No headings in this document.</p>}{entries.map((e,i)=><button key={`${e.id}-${i}`} type="button" aria-current={active===e.id?'location':undefined} style={{paddingLeft:10+(e.level-min)*12}} title={e.label} onClick={()=>{const root=rootRef.current;if(root)root.scrollTo({top:root.scrollTop+e.element.getBoundingClientRect().top-root.getBoundingClientRect().top-16,behavior:'smooth'});}}>{e.label}</button>)}</aside>;
}
