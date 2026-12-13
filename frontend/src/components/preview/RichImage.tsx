import { useEffect, useState } from 'react';
import { createPortal } from 'react-dom';
import { copyText } from '../../utils/clipboard';

export const isImageLink = (url:string) => /\.(png|jpe?g|gif|webp|svg|bmp|ico|avif)(?:[?#].*)?$/i.test(url) && !/^(javascript|file|vbscript):/i.test(url);
export function svgImage(source:string):string | undefined {
  const doc = new DOMParser().parseFromString(source,'image/svg+xml');
  if(doc.querySelector('parsererror') || doc.documentElement.localName !== 'svg' || doc.documentElement.namespaceURI !== 'http://www.w3.org/2000/svg') return;
  // Strip active content before saving or displaying inline SVG.
  doc.querySelectorAll('script,foreignObject,iframe,object,embed,style,animate,set,animateTransform,animateMotion').forEach(el=>el.remove());
  for(const el of Array.from(doc.querySelectorAll('*'))) for(const attr of Array.from(el.attributes)) {
    if(/^on/i.test(attr.name) || attr.localName==='style' || (attr.localName==='href' && !attr.value.startsWith('#')) || /url\(\s*[^#]/i.test(attr.value)) el.removeAttributeNode(attr);
  }
  return 'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(new XMLSerializer().serializeToString(doc.documentElement));
}
export function RichImage({src,alt,onImage,onSave}:{src?:string;alt?:string;onImage?:(s:string)=>Promise<string|undefined>;onSave?:(s:string)=>Promise<string>}) {
  const [url,setUrl]=useState<string>(); const [failed,setFailed]=useState(false);
  const [open,setOpen]=useState(false); const [zoom,setZoom]=useState(0); const [status,setStatus]=useState('');
  useEffect(()=>{let live=true;setUrl(undefined);setFailed(false);setOpen(false);setStatus('');
    if(!src || /^sandbox:/i.test(src)){setFailed(true);return;}
    if(/^https?:\/\//i.test(src) || /^data:image\/(png|jpeg|gif|webp|bmp|svg\+xml|avif|x-icon)(?:;[^,]*)?,/i.test(src)){setUrl(src);return;}
    if(/^[a-z][a-z0-9+.-]*:/i.test(src) || !onImage){setFailed(true);return;}
    onImage(src).then(v=>{if(live){setUrl(v);setFailed(!v)}}).catch(()=>{if(live)setFailed(true)});return()=>{live=false};
  },[src,onImage]);
  useEffect(()=>{if(!open)return;const close=(e:KeyboardEvent)=>{if(e.key==='Escape'){e.stopPropagation();setOpen(false)}};window.addEventListener('keydown',close,true);return()=>window.removeEventListener('keydown',close,true)},[open]);
  const action=async(fn:()=>Promise<unknown>,message:string)=>{try{await fn();setStatus(message)}catch{setStatus('Action failed')}};
  const copyImage=async()=>{if(!url)throw Error();const img=new Image();img.src=url;await img.decode();if(img.naturalWidth*img.naturalHeight>16000000)throw Error();const c=document.createElement('canvas');c.width=img.naturalWidth;c.height=img.naturalHeight;c.getContext('2d')!.drawImage(img,0,0);const blob=await new Promise<Blob|null>(r=>c.toBlob(r,'image/png'));if(!blob)throw Error();await navigator.clipboard.write([new ClipboardItem({'image/png':blob})]);};
  const controls=<span className="studio-media-actions"><button type="button" onClick={()=>void action(copyImage,'Image copied')}>Copy image</button><button type="button" onClick={()=>void action(()=>copyText(src||''),'Link copied')}>Copy link</button>{onSave&&url&&<button type="button" onClick={()=>void action(async()=>{const path=await onSave(url);await copyText(path)},'Saved; Markdown link copied')}>Save to workspace</button>}<span role="status">{status}</span></span>;
  if(failed)return <span className="studio-media-error">Image unavailable: {alt||src} {src?.startsWith('sandbox:')?'— download from ChatGPT and add to workspace.':''}</span>;
  if(!url)return <span className="studio-media-error">Loading image…</span>;
  return <span className="studio-media" onContextMenu={e=>{e.preventDefault();setZoom(0);setOpen(true)}}><button type="button" className="studio-media-image" onClick={()=>{setZoom(0);setOpen(true)}}><img src={url} alt={alt||'Image'} loading="lazy" referrerPolicy="no-referrer" onError={()=>setFailed(true)}/></button>{alt&&<span className="studio-media-caption">{alt}</span>}{controls}{open&&createPortal(<div className="studio-media-overlay" role="dialog" aria-modal="true" aria-label={alt||'Image viewer'} onClick={()=>setOpen(false)}><div className="studio-media-modal" onClick={e=>e.stopPropagation()}><div className="studio-media-actions"><button onClick={()=>setZoom(z=>Math.max(25,(z||100)-25))}>−</button><span>{zoom?zoom+'%':'Fit'}</span><button onClick={()=>setZoom(z=>Math.min(400,(z||100)+25))}>+</button><button onClick={()=>setZoom(0)}>Fit</button><button autoFocus onClick={()=>setOpen(false)}>Close</button></div><div className="studio-media-scroll"><img src={url} alt={alt||'Image'} referrerPolicy="no-referrer" style={zoom?{width:zoom+'%',maxWidth:'none'}:{maxWidth:'100%',maxHeight:'70vh'}}/></div>{controls}</div></div>,document.body)}</span>;
}
