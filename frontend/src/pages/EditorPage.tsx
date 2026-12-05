import React, { useState, useEffect, useRef } from 'react';
import {
  ArrowLeft,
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
import { DocumentData, BreadcrumbItem, FileItem, SettingsData } from '../types';
import { Breadcrumb } from '../components/layout/Breadcrumb';
import { MarkdownPreview } from '../components/preview/MarkdownPreview';
import { MarkdownEditor } from '../components/editor/MarkdownEditor';
import { EditorToolbar } from '../components/editor/EditorToolbar';
import { PageScroller } from '../components/editor/PageScroller';
import { useEditor } from '../hooks/useEditor';

interface EditorPageProps {
  document: DocumentData;
  searchTarget?: {line:number;query:string;stamp:number} | null;
  breadcrumbs: BreadcrumbItem[];
  sidebarItems: FileItem[];
  settings: SettingsData;
  onNavigateBreadcrumb: (path: string) => void;
  onGoBack: () => void;
  onOpenFile: (path: string) => void;
  onSaveFile: (path: string, content: string) => Promise<boolean>;
  onExport: (format: string) => void;
  onDeleteFile: () => void;
  onNewFile: () => void;
}

export function EditorPage({
  document,
  searchTarget,
  breadcrumbs,
  sidebarItems,
  settings,
  onNavigateBreadcrumb,
  onGoBack,
  onOpenFile,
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

  useEffect(() => {
    const handler = (e:KeyboardEvent) => {
      if (e.ctrlKey && !e.shiftKey && e.key.toLowerCase() === 'f') { e.preventDefault(); setFindOpen(true); requestAnimationFrame(() => findRef.current?.focus()); }
      if (e.key === 'Escape' && findOpen) { e.preventDefault(); setFindOpen(false); }
    }; window.addEventListener('keydown',handler); return () => window.removeEventListener('keydown',handler);
  },[findOpen]);
  useEffect(() => { if (searchTarget) { switchTab('code'); setQuery(searchTarget.query); setFindOpen(true); setIndex(0); } },[searchTarget?.stamp]);
  useEffect(() => {
    if (!findOpen || !query) { setCount(0); return; }
    const escaped = query.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
    const regex = new RegExp(whole ? '\\b'+escaped+'\\b' : escaped,matchCase?'g':'gi');
    if (mode === 'preview') {
      const root = previewContainerRef.current; if (!root) return;
      const walker = window.document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
      const ranges: Range[] = []; let node: Node | null;
      while ((node = walker.nextNode())) { if (node.parentElement?.closest('button')) continue; for (const m of (node.textContent || '').matchAll(regex)) { const r=window.document.createRange(); r.setStart(node,m.index!); r.setEnd(node,m.index!+m[0].length); ranges.push(r); } }
      setCount(ranges.length); const current = ranges[index % ranges.length];
      const highlights = (CSS as any).highlights; const HighlightClass = (window as any).Highlight;
      if (highlights && HighlightClass) { highlights.set('studio-find',new HighlightClass(...ranges)); if(current) highlights.set('studio-find-current',new HighlightClass(current)); }
      if (current) current.startContainer.parentElement?.scrollIntoView({block:'center'});
      return () => { highlights?.delete('studio-find'); highlights?.delete('studio-find-current'); };
    }
    const ta = mode === 'code' ? codeTextareaRef.current : textareaRef.current; if (!ta) return;
    const matches = Array.from(ta.value.matchAll(regex)); setCount(matches.length);
    const m = matches[index % matches.length]; if(m) { ta.setSelectionRange(m.index!,m.index!+m[0].length); ta.scrollTop = Math.max(0,ta.value.slice(0,m.index).split('\n').length * fontSize * 1.6 - ta.clientHeight/2); }
  },[findOpen,query,matchCase,whole,index,mode,document.content,editContent,fontSize]);
  useEffect(() => { if (!searchTarget || mode !== 'code') return; const ta=codeTextareaRef.current; if(!ta) return; const offset=ta.value.split('\n').slice(0,searchTarget.line-1).reduce((n,l)=>n+l.length+1,0); const pos=ta.value.toLowerCase().indexOf(searchTarget.query.toLowerCase(),offset); if(pos>=0) { ta.setSelectionRange(pos,pos+searchTarget.query.length); ta.scrollTop=Math.max(0,(searchTarget.line-1)*fontSize*1.6-ta.clientHeight/2); } },[searchTarget?.stamp,mode]);
  const handleSave = async () => {
    setSaving(true);
    const success = await onSaveFile(document.path, editContent);
    setSaving(false);
    if (success) {
      cancelEditing();
    }
  };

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
    <div className="studio-editor-page flex-1 flex h-full overflow-hidden bg-github-bg select-none">
      {/* Main Document Content Area */}
      <div className="relative flex-1 flex flex-col h-full min-w-0 bg-github-bg">
        <div className="studio-breadcrumb"><Breadcrumb items={breadcrumbs} onNavigate={onNavigateBreadcrumb} onBack={onGoBack}/></div>
        <div className="studio-document-toolbar">
          <div className="studio-document-name"><FileText size={16}/><span>{document.name}</span><button onClick={onGoBack} title="Close file"><X size={14}/></button></div>
          <div className="flex items-center gap-2">
            <div className="flex items-center gap-1 border-r border-github-border pr-2"><button className="studio-mode" title="Decrease font size" onClick={()=>changeFont(fontSize-1)}>A−</button><button title="Reset font size" className="text-xs text-github-muted" onClick={()=>changeFont(settings.font_size || 14)}>{fontSize}px</button><button className="studio-mode" title="Increase font size" onClick={()=>changeFont(fontSize+1)}>A+</button></div>
            {mode !== 'editing' && <><button className={mode === 'preview' ? 'studio-mode active' : 'studio-mode'} onClick={() => switchTab('preview')}><Eye size={16}/> Preview</button><button className={mode === 'code' ? 'studio-mode active' : 'studio-mode'} onClick={() => switchTab('code')}><CodeIcon size={16}/> Code</button><button className="studio-mode" onClick={startEditing}><Edit3 size={16}/> Edit</button></>}
            <div className="relative"><button className="studio-mode" title="Export" onClick={() => setShowExportMenu(!showExportMenu)}><Download size={16}/></button>{showExportMenu && <div className="absolute right-0 top-full z-30 bg-github-card border border-github-border rounded p-2 w-36">{['html','pdf'].map(format => <button key={format} className="block p-2" onClick={() => {onExport(format); setShowExportMenu(false);}}>Export {format.toUpperCase()}</button>)}</div>}</div>
          </div>
        </div>
        {/* Toolbar when in Edit Mode */}
        {mode === 'editing' && <EditorToolbar actions={toolbarActions} />}

        {/* Central Viewport / Editor / Preview */}
        <div className="flex-1 flex flex-col min-h-0 overflow-hidden relative studio-document-body">
          {findOpen && <div className="flex justify-end p-2"><div className="flex items-center gap-2 bg-github-card border border-github-border rounded-md p-2"><input ref={findRef} className="bg-github-bg text-sm px-2 py-1 rounded w-36" placeholder="Find..." value={query} onChange={e=>{setQuery(e.target.value);setIndex(0);}} onKeyDown={e=>{if(e.key==='Enter'){e.preventDefault();setIndex(i=>count?(i+(e.shiftKey?count-1:1))%count:0);}}}/><button title="Match case" style={{color:matchCase?'#A78BFA':undefined}} onClick={()=>{setMatchCase(!matchCase);setIndex(0);}}>Aa</button><button title="Whole word" style={{color:whole?'#A78BFA':undefined}} onClick={()=>{setWhole(!whole);setIndex(0);}}>ab</button><span className="text-xs">{count?`${index%count+1} of ${count}`:'No results'}</span><button title="Previous match" onClick={()=>setIndex(i=>count?(i+count-1)%count:0)}>↑</button><button title="Next match" onClick={()=>setIndex(i=>count?(i+1)%count:0)}>↓</button><button title="Close search" onClick={()=>setFindOpen(false)}><X size={14}/></button></div></div>}
          {mode === 'preview' && (
            <MarkdownPreview
              content={document.content}
              fontSize={fontSize}
              containerRef={previewContainerRef}
            />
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
            />
          )}

        </div>

        {/* Keep save controls only while editing. */}
        {mode === 'editing' && (
          <div className="px-6 py-3 border-t border-github-border flex items-center justify-end gap-2 bg-github-card">
            <button
              onClick={cancelEditing}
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
