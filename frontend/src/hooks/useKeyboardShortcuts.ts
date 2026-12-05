import { useEffect, useRef } from 'react';
import { matchShortcut, type Shortcut } from '../config/shortcuts';
export function useKeyboardShortcuts(actions: Partial<Record<Shortcut,(e:KeyboardEvent)=>boolean|void>>) {
 const latest=useRef(actions); latest.current=actions;
 useEffect(()=>{const handler=(e:KeyboardEvent)=>{
  if(e.defaultPrevented || document.querySelector('[role="dialog"],[role="menu"],[role="listbox"]')) return;
  const id=matchShortcut(e); if(!id)return;
  const action=latest.current[id]; if(!action)return;
  if(e.repeat){e.preventDefault();return;}
  if(action(e)!==false){e.preventDefault();e.stopImmediatePropagation();}
 }; window.addEventListener('keydown',handler);return ()=>window.removeEventListener('keydown',handler);},[]);
}
