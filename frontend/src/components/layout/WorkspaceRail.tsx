import { useState } from 'react';
import { Home, Folder, FolderOpen, Search, Settings, FileText, ChevronRight, ChevronDown } from 'lucide-react';
import { PythonApi } from '../../services/python-api';
import type { Workspace, FileItem, AppView } from '../../types';

interface Props {
  workspace: Workspace | null;
  view: AppView;
  activePath?: string;
  onHome: () => void;
  onWorkspace: () => void;
  onSearch: () => void;
  onSettings: () => void;
  onFolder: (path: string) => void;
  onFile: (path: string) => void;
}

function TreeFolder({ name, path, count, activePath, onFolder, onFile }: { name: string; path: string; count?: number; activePath?: string; onFolder: Props['onFolder']; onFile: Props['onFile'] }) {
  const [open, setOpen] = useState(false);
  const [items, setItems] = useState<FileItem[]>([]);
  const [error, setError] = useState(false);
  async function toggle() {
    if (open) { setOpen(false); return; }
    setOpen(true);
    try { const result = await PythonApi.getFolderContents(path); setItems(result.items || []); setError(!result.success); }
    catch { setError(true); }
  }
  return <div>
    <div className={`studio-tree-row ${activePath === path ? 'studio-active bg-github-selected' : ''}`}>
      <button onClick={toggle} aria-label={open ? 'Collapse folder' : 'Expand folder'} aria-expanded={open}>{open ? <ChevronDown size={13}/> : <ChevronRight size={13}/>}</button>
      <button className="studio-tree-name" onClick={() => onFolder(path)}>{open ? <FolderOpen size={15}/> : <Folder size={15}/>}<span>{name}</span>{count !== undefined && <small>{count}</small>}</button>
    </div>
    {open && <div className="studio-tree-children">{error ? <small>Unable to open folder</small> : items.map(item => item.is_directory ? <TreeFolder key={item.path} name={item.name} path={item.path} activePath={activePath} onFolder={onFolder} onFile={onFile}/> : <button key={item.path} className={`studio-tree-row studio-tree-name ${activePath === item.path ? 'studio-active bg-github-selected' : ''}`} onClick={() => onFile(item.path)}><FileText size={14}/><span>{item.name}</span></button>)}</div>}
  </div>;
}

export function WorkspaceRail(p: Props) {
  const inWorkspace = !!p.workspace && p.view !== 'welcome';
  return <>
    <nav className="studio-rail" aria-label="Main navigation">
      <button className={p.view === 'welcome' ? 'studio-active' : ''} onClick={p.onHome} title="Your projects" aria-label="Your projects"><Home size={20}/></button>
      <button disabled={!inWorkspace} className={inWorkspace && p.view !== 'settings' ? 'studio-active' : ''} onClick={p.onWorkspace} title="Workspace" aria-label="Workspace"><FolderOpen size={20}/></button>
      <button disabled={!inWorkspace} onClick={p.onSearch} title="Search" aria-label="Search"><Search size={20}/></button>
      <button className={`studio-rail-settings ${p.view === 'settings' ? 'studio-active' : ''}`} onClick={p.onSettings} title="Settings" aria-label="Settings"><Settings size={20}/></button>
    </nav>
    {inWorkspace && p.workspace && (p.view === 'home' || p.view === 'category') && <aside className="studio-workspace" key={p.workspace.path}>
      <div className="studio-workspace-heading">Workspace</div>
      <button className="studio-search" onClick={p.onSearch}><Search size={15}/> Search...</button>
      <div className="studio-workspace-label">Folders</div>
      <div className="studio-tree-row bg-github-selected"><button className="studio-tree-name" onClick={p.onWorkspace}><FolderOpen size={15}/><span>{p.workspace.display_name || p.workspace.name}</span></button></div>
      <div className="studio-tree-children">{p.workspace.categories.map(cat => <TreeFolder key={cat.path} name={cat.name} path={cat.path} count={cat.file_count} activePath={p.activePath} onFolder={p.onFolder} onFile={p.onFile}/>)}
      {(p.workspace.root_files || []).map(item => <button key={item.path} className="studio-tree-row studio-tree-name" onClick={() => p.onFile(item.path)}><FileText size={14}/><span>{item.name}</span></button>)}</div>
    </aside>}
  </>;
}
