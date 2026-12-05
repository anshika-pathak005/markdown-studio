import { useKeyboardShortcuts } from '../../hooks/useKeyboardShortcuts';
import { useState, useEffect } from 'react';
import { Home, Folder, FolderOpen, Search, Settings, FileText, ChevronRight, ChevronDown, FilePlus, FolderPlus, MoreHorizontal } from 'lucide-react';
import { PythonApi } from '../../services/python-api';
import type { Workspace, FileItem, AppView } from '../../types';

interface Props {
  workspace: Workspace | null;
  view: AppView;
  activePath?: string;
  onNewFile: () => void;
  onNewFolder: () => void;
  onItemMenu: (item: FileItem, x: number, y: number) => void;
  onRenameItem: (item: FileItem)=>void;
  onDeleteItem: (item: FileItem)=>void;
  treeRevision: FileItem[];
  onHome: () => void;
  onWorkspace: () => void;
  onSearch: () => void;
  onSettings: () => void;
  onFolder: (path: string) => void;
  onFile: (path: string) => void;
}

function TreeFolder({ name, path, count, activePath, onFolder, onFile, revision, onItemMenu, root = false }: { onItemMenu: Props['onItemMenu']; root?: boolean; name: string; path: string; count?: number; revision: FileItem[]; activePath?: string; onFolder: Props['onFolder']; onFile: Props['onFile'] }) {
  const [open, setOpen] = useState(false);
  const [items, setItems] = useState<FileItem[]>([]);
  const [error, setError] = useState(false);
  const norm = (v: string) => v.replace(/\\/g, '/').toLowerCase().replace(/\/$/, '');
  useEffect(() => { if (activePath && (norm(activePath) === norm(path) || norm(activePath).startsWith(norm(path) + '/'))) setOpen(true); }, [activePath, path]);
  useEffect(() => {
    if (!open) return;
    let alive = true;
    PythonApi.getFolderContents(path).then(result => { if (alive) { setItems(result.items || []); setError(!result.success); } }).catch(() => { if (alive) setError(true); });
    return () => { alive = false; };
  }, [open, path, revision]);
  const folderItem: FileItem = {name, path, is_directory:true, is_markdown:false, modified_str:'', parent_name:''};
  function toggle() { setOpen(v => !v); }
  return <div>
    <div onContextMenu={e => { if (!root) { e.preventDefault(); e.stopPropagation(); onItemMenu(folderItem,e.clientX,e.clientY); } }} className={`studio-tree-row ${activePath && norm(activePath) === norm(path) ? 'studio-active bg-github-selected' : ''}`}>
      <button onClick={toggle} aria-label={open ? 'Collapse folder' : 'Expand folder'} aria-expanded={open}>{open ? <ChevronDown size={13}/> : <ChevronRight size={13}/>}</button>
      <button data-item={root?undefined:JSON.stringify(folderItem)} className="studio-tree-name" onClick={() => { setOpen(true); onFolder(path); }}>{open ? <FolderOpen size={15}/> : <Folder size={15}/>}<span>{name}</span>{count !== undefined && <small>{count}</small>}</button>
      {!root && <button className="studio-tree-more" title="More actions" onClick={e=>{e.stopPropagation();const r=e.currentTarget.getBoundingClientRect();onItemMenu(folderItem,r.left,r.bottom);}}><MoreHorizontal size={15}/></button>}
    </div>
    {open && <div className="studio-tree-children">{error ? <small>Unable to open folder</small> : items.map(item => item.is_directory ? <TreeFolder key={item.path} name={item.name} path={item.path} revision={revision} activePath={activePath} onFolder={onFolder} onFile={onFile} onItemMenu={onItemMenu}/> : <div key={item.path} onContextMenu={e=>{e.preventDefault();e.stopPropagation();onItemMenu(item,e.clientX,e.clientY);}} className={`studio-tree-row ${activePath && norm(activePath) === norm(item.path) ? 'studio-active bg-github-selected' : ''}`}><button data-item={JSON.stringify(item)} className="studio-tree-name" onClick={() => onFile(item.path)}><FileText size={14}/><span>{item.name}</span></button><button className="studio-tree-more" title="More actions" onClick={e=>{const r=e.currentTarget.getBoundingClientRect();onItemMenu(item,r.left,r.bottom);}}><MoreHorizontal size={15}/></button></div>)}</div>}
  </div>;
}

export function WorkspaceRail(p: Props) {
  const focusedItem = () => {const el=document.activeElement;if(!(el instanceof HTMLElement)||!el.closest('.studio-workspace'))return null;const raw=el.dataset.item; if(!raw)return null;try{return JSON.parse(raw) as FileItem;}catch{return null;}};
  useKeyboardShortcuts({rename:()=>{const item=focusedItem();if(!item)return false;p.onRenameItem(item);},delete:()=>{const item=focusedItem();if(!item)return false;p.onDeleteItem(item);}});
  const inWorkspace = !!p.workspace && p.view !== 'welcome';
  if (p.view === "welcome") return null;
  return <>
    <nav className="studio-rail" aria-label="Main navigation">
      <button className="" onClick={p.onHome} title="Your projects" aria-label="Your projects"><Home size={20}/></button>
      <button disabled={!inWorkspace} className={inWorkspace && p.view !== 'settings' ? 'studio-active' : ''} onClick={p.onWorkspace} title="Workspace" aria-label="Workspace"><FolderOpen size={20}/></button>
      <button disabled={!inWorkspace} onClick={p.onSearch} title="Search" aria-label="Search"><Search size={20}/></button>
      <button className={`studio-rail-settings ${p.view === 'settings' ? 'studio-active' : ''}`} onClick={p.onSettings} title="Settings" aria-label="Settings"><Settings size={20}/></button>
    </nav>
    {inWorkspace && p.workspace && (p.view === 'home' || p.view === 'category' || p.view === 'editor') && <aside className="studio-workspace" key={p.workspace.path}>
      <div className="studio-workspace-heading">EXPLORER <div className="studio-explorer-actions"><button title="New File" onClick={p.onNewFile}><FilePlus size={17}/></button><button title="New Folder" onClick={p.onNewFolder}><FolderPlus size={17}/></button></div></div>
      <TreeFolder name={p.workspace.display_name || p.workspace.name} path={p.workspace.path} activePath={p.activePath} revision={p.treeRevision} onFolder={p.onFolder} onFile={p.onFile} onItemMenu={p.onItemMenu} root/>
    </aside>}
  </>;
}
