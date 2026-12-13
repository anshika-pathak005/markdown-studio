import { saveMedia } from '../utils/media';
import { useKeyboardShortcuts } from '../hooks/useKeyboardShortcuts';
import React, { useState, useEffect, useRef } from 'react';
import {
  ArrowLeft,
  ArrowRight,
  Edit3,
  FileText,
  Folder,
  Eye,
  Code as CodeIcon,
  Download,
  Share2,
  Trash2,
  Copy,
  ChevronRight,
  ChevronDown,
  FolderPlus,
  FilePlus,
  Save,
  X,
} from 'lucide-react';
import type { DocumentData, BreadcrumbItem, FileItem, SettingsData } from '../types';
import { Breadcrumb } from '../components/layout/Breadcrumb';
import { DocumentOutline } from '../components/preview/DocumentOutline';
import { MarkdownPreview } from '../components/preview/MarkdownPreview';
import { MarkdownEditor } from '../components/editor/MarkdownEditor';
import { EditorToolbar } from '../components/editor/EditorToolbar';
import { PageScroller } from '../components/editor/PageScroller';
import { Dialog } from '../components/common/Dialog';
import { useEditor } from '../hooks/useEditor';

type LinkLocation = {path:string; top:number; left:number; anchor?:string};
interface EditorPageProps {
  standalone?: boolean;
  navigationReset: number;
  onHistoryOpen: (path:string)=>Promise<boolean>;
  document: DocumentData;
  searchTarget?: {line:number;query:string;stamp:number} | null;
  breadcrumbs: BreadcrumbItem[];
  sidebarItems: FileItem[];
  settings: SettingsData;
  onNavigateBreadcrumb: (path: string) => void;
  onGoBack: () => void;
  onOpenFile: (path: string) => void;
  onLinkedDocument: (result: any) => void;
  anchorTarget?: string;
  onAnchorTarget: (anchor: string) => void;
  onSaveFile: (path: string, content: string) => Promise<boolean>;
  onExport: (format: string) => void;
  onDeleteFile: () => void;
  onNewFile: () => void;
}

export function EditorPage({
  document, standalone=false,
  navigationReset, onHistoryOpen,
  searchTarget,
  breadcrumbs,
  sidebarItems,
  settings,
  onNavigateBreadcrumb,
  onGoBack,
  onOpenFile, onLinkedDocument, anchorTarget, onAnchorTarget,
  onSaveFile,
  onExport,
  onDeleteFile,
  onNewFile,
}: EditorPageProps) {
  const {
    mode,
    editContent,
    isModified,
    textareaRef,
    startEditing,
    cancelEditing,
    handleContentChange,
    switchTab,
    toolbarActions,
  } = useEditor(document);

  useEffect(()=>{if(standalone) void window.pywebview?.api?.set_dirty?.(isModified);},[standalone,isModified]);
  const [fontSize, setFontSize] = useState(() => { try { return Math.max(12,Math.min(28,Number(localStorage.getItem('studio.documentFont')) || settings.font_size || 14)); } catch { return settings.font_size || 14; } });
  const changeFont = (n:number) => { const size = Math.max(12,Math.min(28,n)); setFontSize(size); try { localStorage.setItem('studio.documentFont',String(size)); } catch {} };
  const [findOpen,setFindOpen] = useState(false);
  const [query,setQuery] = useState('');
  const [matchCase,setMatchCase] = useState(false);
  const [whole,setWhole] = useState(false);
  const [index,setIndex] = useState(0);
  const [count,setCount] = useState(0);
  const findRef = useRef<HTMLInputElement>(null);
  const [saving, setSaving] = useState(false);
  const [openRequest,setOpenRequest] = useState<{token:string;name:string}|null>(null);
  const [switching,setSwitching] = useState(false);
  const switchLock = useRef(false);
  const saveLock = useRef(false);
  const requestDialog = useRef<HTMLDialogElement>(null);
  const latest = useRef({isModified,editContent,saving});
  latest.current = {isModified,editContent,saving};
  const finishRequest = async (request:{token:string;name:string}, action:'save'|'discard'|'cancel') => {
    if(switchLock.current)return;
    switchLock.current=true;setSwitching(true);
    try {
      const result = await window.pywebview?.api?.finish_open_request?.(request.token,action,latest.current.editContent);
      if(!result?.success) { window.alert(result?.error || 'Could not open file. Current file retained.'); return; }
      if(result.document) onLinkedDocument({document:result.document,breadcrumbs:[],sidebar_items:[]});
    } catch(e) { window.alert(String(e)); }
    finally {setOpenRequest(null);setSwitching(false);switchLock.current=false;}
  };
  const finishRef = useRef(finishRequest);
  finishRef.current=finishRequest;
  useEffect(()=>{
    if(!standalone)return;
    let active=true, polling=false;
    const timer=window.setInterval(async()=>{
      if(!active || polling || switchLock.current || saveLock.current || latest.current.saving || openRequest)return;
      polling=true;
      try {
        const request=await window.pywebview?.api?.poll_open_request?.();
        if(!active || !request)return;
        if(request.error){window.alert(request.error);return;}
        if(request.token && request.name){
          const next={token:request.token,name:request.name};
          // Always prompt if an edit or save started while the poll was in flight.
          if(latest.current.isModified || saveLock.current || latest.current.saving)setOpenRequest(next);
          else await finishRef.current(next,'discard');
        }
      } catch(e){console.error('Standalone open request:',e);}
      finally{polling=false;}
    },350);
    return()=>{active=false;window.clearInterval(timer);};
  },[standalone,openRequest]);
  useEffect(()=>{
    const dialog=requestDialog.current;
    if(openRequest && dialog && !dialog.open)dialog.showModal();
    else if(!openRequest && dialog?.open)dialog.close();
  },[openRequest]);
  const [outlineOpen,setOutlineOpen]=useState(false);
  const taskLock=useRef(false);
  const saveTask=async(content:string)=>{
    if(switchLock.current || openRequest || taskLock.current || saving || mode!=='preview')return;
    taskLock.current=true;saveLock.current=true;setSaving(true);
    try{await onSaveFile(document.path,content);}finally{taskLock.current=false;saveLock.current=false;setSaving(false);}
  };
  const [showExportMenu, setShowExportMenu] = useState(false);

  // References to active content containers for accurate 70% viewport scrolling
  const previewContainerRef = useRef<HTMLDivElement>(null);
  const codeTextareaRef = useRef<HTMLTextAreaElement>(null);

  // Automatically start in writable Edit Mode for new files and focus cursor
  useEffect(() => {
    if (document.is_new) {
      startEditing();
    }
  }, [document.is_new, startEditing]);

  const pendingSearch = useRef<{line:number;query:string;stamp:number} | null>(null);
  useEffect(() => {
    pendingSearch.current = searchTarget || null;
    if (searchTarget) { switchTab('preview'); setQuery(searchTarget.query); setMatchCase(false); setWhole(false); setFindOpen(true); setIndex(0); }
  },[searchTarget?.stamp]);
  useEffect(() => {
    if (!findOpen || !query) { setCount(0); return; }
    const escaped = query.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
    const regex = new RegExp(whole ? '\\b'+escaped+'\\b' : escaped,matchCase?'g':'gi');
    if (mode === 'preview') {
      const root = previewContainerRef.current; if (!root) return;
      const walker = window.document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
      const ranges: Range[] = []; let node: Node | null;
      while ((node = walker.nextNode())) { if (node.parentElement?.closest('button,style,script')) continue; for (const m of (node.textContent || '').matchAll(regex)) { const r=window.document.createRange(); r.setStart(node,m.index!); r.setEnd(node,m.index!+m[0].length); ranges.push(r); } }
      setCount(ranges.length);
      let activeIndex = index;
      const target = pendingSearch.current;
      if (target && query === target.query && !matchCase && !whole) {
        const distance = (r:Range) => {
          const el = r.startContainer.parentElement?.closest('[data-source-line]');
          if (!el) return Infinity;
          const start = Number(el.getAttribute('data-source-line'));
          const end = Number(el.getAttribute('data-source-end') || start);
          return target.line < start ? start-target.line : target.line > end ? target.line-end : 0;
        };
        if (ranges.length) {
          activeIndex = ranges.reduce((best,r,i)=>distance(r)<distance(ranges[best])?i:best,0);
          setIndex(activeIndex);
        } else {
          const blocks = Array.from(root.querySelectorAll('[data-source-line]'));
          blocks.find(el=>Number(el.getAttribute('data-source-line'))===target.line)?.scrollIntoView({block:'center'});
        }
        pendingSearch.current = null;
      }
      const current = ranges[activeIndex % ranges.length];
      const highlights = (CSS as any).highlights; const HighlightClass = (window as any).Highlight;
      if (highlights && HighlightClass) { highlights.set('studio-find',new HighlightClass(...ranges)); if(current) highlights.set('studio-find-current',new HighlightClass(current)); }
      if (current) current.startContainer.parentElement?.scrollIntoView({block:'center'});
      return () => { highlights?.delete('studio-find'); highlights?.delete('studio-find-current'); };
    }
    const ta = mode === 'code' ? codeTextareaRef.current : textareaRef.current; if (!ta) return;
    const matches = Array.from(ta.value.matchAll(regex)); setCount(matches.length);
    const m = matches[index % matches.length]; if(m) { ta.setSelectionRange(m.index!,m.index!+m[0].length); ta.scrollTop = Math.max(0,ta.value.slice(0,m.index).split('\n').length * fontSize * 1.6 - ta.clientHeight/2); }
  },[findOpen,query,matchCase,whole,index,mode,document.content,editContent,fontSize,searchTarget?.stamp]);
  const [linkDialog,setLinkDialog] = useState<any>(null);
  const [parents,setParents] = useState(false);
  const [zoom,setZoom] = useState(0);
  const [creating,setCreating] = useState(false);
  const [history,setHistory] = useState<{entries:LinkLocation[]; index:number}>({entries:[],index:-1});
  const [busy,setBusy] = useState(false);
  const lock = useRef(false);
  const pending = useRef<{target:LinkLocation; source:LinkLocation; nextIndex?:number; anchor?:string; rollback?:boolean} | null>(null);
  const snapshot = ():LinkLocation => ({path:document.path,top:previewContainerRef.current?.scrollTop || 0,left:previewContainerRef.current?.scrollLeft || 0});
  const anchorElement = (id:string) => Array.from(previewContainerRef.current?.querySelectorAll('[id]') || []).find(e=>e.id===id);
  const commitJump = (source:LinkLocation,target:LinkLocation,nextIndex?:number) => {
    setHistory(old=>{
      if(nextIndex!==undefined){const entries=[...old.entries];entries[old.index]=source;return {entries,index:nextIndex};}
      const entries=old.index<0?[]:old.entries.slice(0,old.index);
      entries.push(source,target);return {entries,index:entries.length-1};
    });
  };
  useEffect(()=>{setHistory({entries:[],index:-1});pending.current=null;lock.current=false;setBusy(false);},[navigationReset]);
  useEffect(()=>{
    const job=pending.current;
    if(!job || job.target.path!==document.path || mode!=='preview')return;
    const frame=requestAnimationFrame(()=>{
      if(pending.current!==job)return;
      const root=previewContainerRef.current;if(!root)return;
      if(job.anchor){const el=anchorElement(job.anchor);if(el)el.scrollIntoView({block:'start'});else {setLinkDialog({kind:'error',error:'Section not found: '+job.anchor});pending.current={source:job.source,target:job.source,rollback:true};void onHistoryOpen(job.source.path).then(ok=>{if(!ok){pending.current=null;lock.current=false;setBusy(false);setHistory({entries:[],index:-1});}});return;}}
      else {root.scrollTop=job.target.top;root.scrollLeft=job.target.left;}
      if(!job.rollback)commitJump(job.source,{...snapshot(),anchor:job.anchor},job.nextIndex);
      pending.current=null;lock.current=false;setBusy(false);
    });return ()=>cancelAnimationFrame(frame);
  },[document.path,mode,busy]);
  const jumpHistory = async (delta:number) => {
    const next=history.index+delta;
    if(lock.current || mode!=='preview' || next<0 || next>=history.entries.length || linkDialog)return;
    const source=snapshot(), target=history.entries[next];
    lock.current=true;setBusy(true);setFindOpen(false);
    if(target.path===document.path){const root=previewContainerRef.current;if(root){root.scrollTop=target.top;root.scrollLeft=target.left;}commitJump(source,target,next);lock.current=false;setBusy(false);return;}
    pending.current={source,target,nextIndex:next};
    if(!await onHistoryOpen(target.path)){pending.current=null;lock.current=false;setBusy(false);}
  };
  useEffect(()=>{if(anchorTarget && mode==='preview'){const el=anchorElement(anchorTarget);if(el)el.scrollIntoView({block:'start'});else setLinkDialog({kind:'error',error:'Section not found: '+anchorTarget});onAnchorTarget('');}},[anchorTarget,document.path,mode]);
  const resolveLink = async (href:string) => (window.pywebview?.api as any)?.resolve_link(document.path,href);
  const loadImage = React.useCallback(async (src:string) => {
    if(/^https?:\/\//i.test(src)) return src;
    try {const r=await (window.pywebview?.api as any)?.resolve_link(document.path,src);return r?.kind==='image'?r.url:undefined;}catch{return undefined;}
  },[document.path]);
  const followLink = async (href:string) => {
    if(lock.current)return;
    lock.current=true;setBusy(true);
    const source=snapshot();
    try {
      if(href.startsWith('#')) {
        const id=decodeURIComponent(href.slice(1)),el=anchorElement(id);
        if(!el){setLinkDialog({kind:'error',error:'Section not found: '+id});return;}
        setFindOpen(false);el.scrollIntoView({block:'start'});const target={...snapshot(),anchor:id};
        if(target.top!==source.top || target.left!==source.left)commitJump(source,target);return;
      }
      const r=await resolveLink(href);
      if(r?.kind==='file'){
        setFindOpen(false);
        if(r.path===document.path){const el=r.anchor?anchorElement(r.anchor):null;if(r.anchor&&!el){setLinkDialog({kind:'error',error:'Section not found: '+r.anchor});return;}if(el)el.scrollIntoView({block:'start'});else if(previewContainerRef.current)previewContainerRef.current.scrollTop=0;const target=snapshot();if(target.top!==source.top)commitJump(source,target);return;}
        pending.current={source,target:{path:r.path,top:0,left:0},anchor:r.anchor || undefined};
        if(!await onHistoryOpen(r.path))pending.current=null;
      }
      else if(r?.kind==='external') return;
      else {setParents(false);setZoom(0);setLinkDialog(r || {kind:'error',error:'Desktop API unavailable'});}
    } catch(e){pending.current=null;setLinkDialog({kind:'error',error:String(e)});}
    finally {if(!pending.current){lock.current=false;setBusy(false);}}
  };
  const createLinked = async () => {
    setCreating(true);
    try {const r=await (window.pywebview?.api as any)?.create_linked_file(document.path,linkDialog.path,parents);if(r?.success && r.document){setLinkDialog(null);onLinkedDocument(r);}else setLinkDialog({...linkDialog,error:r?.error || 'Creation failed'});}
    catch(e){setLinkDialog({...linkDialog,error:String(e)});}finally{setCreating(false);}
  };
  const handleSave = async () => {
    if(saveLock.current || switchLock.current || openRequest)return;
    saveLock.current=true;setSaving(true);
    try {
      const success = await onSaveFile(document.path, editContent);
      if(success)cancelEditing();
    } finally {saveLock.current=false;setSaving(false);}
  };

  useKeyboardShortcuts({
    find:()=>{setFindOpen(true);requestAnimationFrame(()=>findRef.current?.focus());},
    escape:()=>{if(!findOpen)return false;setFindOpen(false);},
    save:()=>{if(mode==='editing'&&!saving)void handleSave();},
    back:()=>{if(mode!=='preview')return false;void jumpHistory(-1);},
    forward:()=>{if(mode!=='preview')return false;void jumpHistory(1);},
    selectAll:(e)=>{const root=previewContainerRef.current;if(mode!=='preview'||!root||!(e.target instanceof Node)||!root.contains(e.target))return false;const range=window.document.createRange();range.selectNodeContents(root);const selection=window.getSelection();selection?.removeAllRanges();selection?.addRange(range);},
  });

  // Get currently active scrollable content container based on mode
  const getActiveScrollContainer = (): HTMLElement | null => {
    if (mode === 'preview') {
      return previewContainerRef.current;
    }
    if (mode === 'code') {
      return codeTextareaRef.current;
    }
    if (mode === 'editing') {
      return textareaRef.current;
    }
    return null;
  };

  // Page Scroller: Scroll down by 70% of active container visible height
  const handleScrollDown = () => {
    const container = getActiveScrollContainer();
    if (!container) return;
    const delta = container.clientHeight * 0.7;
    container.scrollBy({ top: delta, behavior: 'smooth' });
  };

  // Page Scroller: Scroll up by 70% of active container visible height
  const handleScrollUp = () => {
    const container = getActiveScrollContainer();
    if (!container) return;
    const delta = container.clientHeight * 0.7;
    container.scrollBy({ top: -delta, behavior: 'smooth' });
  };

  return (
    <div onKeyDownCapture={e=>{if(switchLock.current&&!openRequest){e.preventDefault();e.stopPropagation();}}} onBeforeInputCapture={e=>{if(switchLock.current)e.preventDefault();}} className="studio-editor-page flex-1 flex h-full overflow-hidden bg-github-bg">
      <dialog ref={requestDialog} className="bg-github-card text-github-text border border-github-border rounded-lg p-5 w-[440px] max-w-[90vw] backdrop:bg-black/60" onCancel={e=>{e.preventDefault();if(openRequest&&!switching)void finishRequest(openRequest,'cancel');}}>
        <h2 className="font-semibold mb-3">Unsaved changes</h2>
        <p className="text-sm mb-5 break-words">Save changes in {document.name} before opening {openRequest?.name}?</p>
        <div className="flex justify-end gap-3 text-sm">
          <button disabled={switching||saving} onClick={()=>openRequest&&void finishRequest(openRequest,'cancel')}>Cancel</button>
          <button disabled={switching||saving} onClick={()=>openRequest&&void finishRequest(openRequest,'discard')}>Don't Save</button>
          <button disabled={switching||saving} className="bg-[#7C3AED] text-white rounded px-3 py-2" onClick={()=>openRequest&&void finishRequest(openRequest,'save')}>Save &amp; Open</button>
        </div>
      </dialog>
      <Dialog isOpen={!!linkDialog} onClose={()=>{if(!creating)setLinkDialog(null)}} title={linkDialog?.kind==='missing'?'File does not exist':linkDialog?.kind==='image'?linkDialog.name:linkDialog?.error==='Link outside workspace'?'Link outside workspace':'Link error'} maxWidth={linkDialog?.kind==='image'?'max-w-5xl':'max-w-md'}>
        {linkDialog?.kind==='missing' ? <div className="space-y-3 text-sm"><p>Would you like to create the linked file?</p><div>File Name</div><div className="bg-github-bg p-2 rounded">{linkDialog.name}</div><div>Target Location</div><div className="studio-selectable bg-github-bg p-2 rounded break-all">{linkDialog.path}</div><label className="flex gap-2"><input type="checkbox" checked={parents} onChange={e=>setParents(e.target.checked)}/>Create parent folders if they don't exist</label>{linkDialog.error && <p>{linkDialog.error}</p>}<div className="flex justify-end gap-3"><button disabled={creating} onClick={()=>setLinkDialog(null)}>Cancel</button><button disabled={creating} className="bg-[#7C3AED] rounded px-3 py-2" onClick={createLinked}>Create File</button></div></div> : linkDialog?.kind==='image' ? <><div className="overflow-auto max-h-[65vh] flex justify-center"><img src={linkDialog.url} style={zoom?{width:zoom+'%',maxWidth:'none',objectFit:'contain'}:{maxHeight:'65vh',maxWidth:'100%',objectFit:'contain'}}/></div><div className="flex justify-center gap-4 p-3"><button onClick={()=>setZoom(z=>Math.max(25,(z||100)-25))}>−</button><span>{zoom?zoom+'%':'Fit'}</span><button onClick={()=>setZoom(z=>Math.min(400,(z||100)+25))}>+</button><button onClick={()=>setZoom(0)}>Fit to Window</button></div></> : <div className="space-y-3 text-sm"><p>{linkDialog?.error}</p><button onClick={()=>setLinkDialog(null)}>OK</button></div>}
      </Dialog>
      {/* Main Document Content Area */}
      <div className="relative flex-1 flex flex-col h-full min-w-0 bg-github-bg">
        <div className="studio-breadcrumb flex items-center"><div className="flex items-center gap-1 mr-2 select-none"><button title="Link Back (Alt+Left)" aria-label="Link Back" disabled={busy || mode!=='preview' || history.index<=0} className="studio-mode disabled:opacity-30" onClick={()=>void jumpHistory(-1)}><ArrowLeft size={15}/></button><button title="Link Forward (Alt+Right)" aria-label="Link Forward" disabled={busy || mode!=='preview' || history.index>=history.entries.length-1} className="studio-mode disabled:opacity-30" onClick={()=>void jumpHistory(1)}><ArrowRight size={15}/></button></div>{standalone ? <span className="text-xs text-github-muted">Standalone file</span> : <Breadcrumb items={breadcrumbs} onNavigate={onNavigateBreadcrumb} onBack={onGoBack}/>}</div>
        <div className="studio-document-toolbar">
          <div className="studio-document-name"><FileText size={16}/><span>{document.name}</span><button onClick={onGoBack} title="Close file"><X size={14}/></button></div>
          <div className="flex items-center gap-2">
            <div className="flex items-center gap-1 border-r border-github-border pr-2"><button className="studio-mode" title="Decrease font size" onClick={()=>changeFont(fontSize-1)}>A−</button><button title="Reset font size" className="text-xs text-github-muted" onClick={()=>changeFont(settings.font_size || 14)}>{fontSize}px</button><button className="studio-mode" title="Increase font size" onClick={()=>changeFont(fontSize+1)}>A+</button></div>
            {mode !== 'editing' && <><button className={mode === 'preview' ? 'studio-mode active' : 'studio-mode'} onClick={() => switchTab('preview')}><Eye size={16}/> Preview</button><button className={mode === 'code' ? 'studio-mode active' : 'studio-mode'} onClick={() => switchTab('code')}><CodeIcon size={16}/> Code</button><button className="studio-mode" onClick={startEditing}><Edit3 size={16}/> Edit</button></>}
            {mode==='preview' && <button className={outlineOpen?"studio-mode active":"studio-mode"} aria-pressed={outlineOpen} title="Toggle document outline" onClick={()=>setOutlineOpen(v=>!v)}>Outline</button>}
            {!standalone && <div className="relative"><button className="studio-mode" title="Export" onClick={() => setShowExportMenu(!showExportMenu)}><Download size={16}/></button>{showExportMenu && <div className="absolute right-0 top-full z-30 bg-github-card border border-github-border rounded p-2 w-36">{['html','pdf'].map(format => <button key={format} className="block p-2" onClick={() => {onExport(format); setShowExportMenu(false);}}>Export {format.toUpperCase()}</button>)}</div>}</div>}
          </div>
        </div>
        {/* Toolbar when in Edit Mode */}
        {mode === 'editing' && <EditorToolbar actions={toolbarActions} />}

        {/* Central Viewport / Editor / Preview */}
        <div className="flex-1 flex flex-col min-h-0 overflow-hidden relative studio-document-body">
          {findOpen && <div className="flex justify-end p-2"><div className="flex items-center gap-2 bg-github-card border border-github-border rounded-md p-2"><input ref={findRef} className="bg-github-bg text-sm px-2 py-1 rounded w-36" placeholder="Find..." value={query} onChange={e=>{setQuery(e.target.value);setIndex(0);}} onKeyDown={e=>{if(e.key==='Enter'){e.preventDefault();setIndex(i=>count?(i+(e.shiftKey?count-1:1))%count:0);}}}/><button title="Match case" style={{color:matchCase?'#A78BFA':undefined}} onClick={()=>{setMatchCase(!matchCase);setIndex(0);}}>Aa</button><button title="Whole word" style={{color:whole?'#A78BFA':undefined}} onClick={()=>{setWhole(!whole);setIndex(0);}}>ab</button><span className="text-xs">{count?`${index%count+1} of ${count}`:'No results'}</span><button title="Previous match" onClick={()=>setIndex(i=>count?(i+count-1)%count:0)}>↑</button><button title="Next match" onClick={()=>setIndex(i=>count?(i+1)%count:0)}>↓</button><button title="Close search" onClick={()=>setFindOpen(false)}><X size={14}/></button></div></div>}
          {mode === 'preview' && (
            <div className="flex flex-1 min-h-0 min-w-0 overflow-hidden">
            <MarkdownPreview
              content={document.content}
              onLink={followLink}
              onImage={loadImage}
              onSaveImage={src=>saveMedia(document.path,src)}
              fontSize={fontSize}
              containerRef={previewContainerRef}
              onTaskChange={saveTask}
              taskBusy={saving}
            />
            {outlineOpen && <DocumentOutline rootRef={previewContainerRef} content={document.content}/>}
            </div>
          )}

          {mode === 'code' && (
            <MarkdownEditor
              content={document.content}
              onChange={() => {}}
              settings={{...settings,font_size:fontSize}}
              readOnly={true}
              textareaRef={codeTextareaRef}
            />
          )}

          {mode === 'editing' && (
            <MarkdownEditor
              content={editContent}
              onChange={handleContentChange}
              settings={{...settings,font_size:fontSize}}
              textareaRef={textareaRef}
              readOnly={false}
              onPasteImage={blob=>saveMedia(document.path,blob)}
            />
          )}

        </div>

        {/* Keep save controls only while editing. */}
        {mode === 'editing' && (
          <div className="px-6 py-3 border-t border-github-border flex items-center justify-end gap-2 bg-github-card">
            <button
              onClick={()=>{if(!standalone || !isModified || window.confirm("Discard unsaved changes?"))cancelEditing();}}
              className="px-4 py-1.5 text-xs text-github-text hover:bg-github-secondary rounded-md border border-github-border transition-colors cursor-pointer"
            >
              Cancel
            </button>
            <button
              onClick={handleSave}
              disabled={saving}
              className="flex items-center gap-1.5 bg-github-primaryButton hover:bg-github-primaryButtonHover text-github-primaryButtonText text-xs font-medium px-4 py-1.5 rounded-md transition-colors cursor-pointer"
            >
              <Save size={13} />
              <span>{saving ? 'Saving...' : 'Save Changes'}</span>
            </button>
          </div>
        )}
        <div className={mode === 'editing' ? "studio-scroller-anchor editing" : "studio-scroller-anchor"}>
          <PageScroller onScrollUp={handleScrollUp} onScrollDown={handleScrollDown} />
        </div>
      </div>
    </div>
  );
}
