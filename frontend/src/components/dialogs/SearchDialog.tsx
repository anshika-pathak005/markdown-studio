import { useState, useEffect } from 'react';
import { Dialog } from '../common/Dialog';
import type { SearchResultItem } from '../../types';
import { PythonApi } from '../../services/python-api';
import { Search, FileText, Folder } from 'lucide-react';

interface SearchDialogProps {
  isOpen: boolean;
  onClose: () => void;
  onOpenFile: (path: string, line?: number, query?: string) => void;
  onOpenFolder: (path: string) => void;
}

export function SearchDialog({ isOpen, onClose, onOpenFile, onOpenFolder }: SearchDialogProps) {
  const [tab, setTab] = useState('All');
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<SearchResultItem[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!isOpen || !query.trim()) {
      setResults([]);
      return;
    }
    let cancelled = false;
    const timer = setTimeout(async () => {
      setLoading(true);
      try {
        const r = await PythonApi.searchWorkspace(query);
        if (!cancelled) setResults(r);
      } catch { if (!cancelled) setResults([]); } finally {
        if (!cancelled) setLoading(false);
      }
    }, 300);
    return () => { cancelled = true; clearTimeout(timer); };
  }, [query, isOpen]);

  const filtered = results.filter(r => tab === "All" || r.match_type === ({Files:"filename",Folders:"folder",Content:"content"} as Record<string,string>)[tab]);
  const handleOpen = (r: SearchResultItem) => {
    if (r.match_type === "folder") onOpenFolder(r.path);
    else onOpenFile(r.path, r.line_number, query);
    onClose();
    setQuery('');
    setResults([]);
  };

  return (
    <Dialog isOpen={isOpen} onClose={onClose} title="Search Workspace" maxWidth="max-w-lg">
      <div className="space-y-3">
        <div className="flex items-center gap-2 bg-github-bg border border-github-border rounded-md px-3 py-2 focus-within:ring-1 focus-within:ring-github-blue focus-within:border-github-blue">
          <Search size={15} className="text-github-muted flex-shrink-0" />
          <input
            autoFocus
            className="flex-1 bg-transparent text-github-text text-sm focus:outline-none placeholder-github-muted"
            placeholder="Search files, folders and content…"
            value={query}
            onChange={e => setQuery(e.target.value)}
          />
        </div>
        <div className="flex gap-4 border-b border-github-border">{["All","Files","Folders","Content"].map(t => <button key={t} onClick={() => setTab(t)} className="px-2 py-2 text-sm" style={{borderBottom: t === tab ? "2px solid #7C3AED" : "2px solid transparent"}}>{t}</button>)}</div>
        {loading && (
          <div className="text-github-muted text-sm text-center py-4">Searching…</div>
        )}
        {!loading && filtered.length === 0 && query.trim() && (
          <div className="text-github-muted text-sm text-center py-4">No results found</div>
        )}
        {filtered.length > 0 && (
          <div className="max-h-72 overflow-y-auto space-y-1">
            {filtered.map((r, i) => { const ResultIcon = r.match_type === "folder" ? Folder : FileText; return (
              <button
                key={i}
                onClick={() => {if(!window.getSelection()?.toString())handleOpen(r);}}
                className="w-full flex items-start gap-3 px-3 py-2 rounded-md hover:bg-github-secondary text-left transition-colors"
              >
                <ResultIcon size={14} className="text-github-blue mt-0.5 flex-shrink-0" />
                <div className="flex-1 min-w-0">
                  <div className="text-github-text text-sm truncate">{r.name}</div>
                  <div className="studio-selectable text-github-muted text-xs truncate">{r.relative_location}</div>
                  {r.line_text && (
                    <div className="studio-selectable text-github-secondaryText text-xs truncate font-mono mt-0.5">
                      {r.line_number && <span className="text-github-muted mr-1">{r.line_number}:</span>}
                      {r.line_text.split(new RegExp("(" + query.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "gi")).map((part, j) => j % 2 ? <mark key={j} style={{background:"#57338A",color:"white"}}>{part}</mark> : part)}
                    </div>
                  )}
                </div>
                <span className="text-github-muted text-xs flex-shrink-0 self-center">
                  {r.match_type === 'filename' ? 'File' : r.match_type === 'folder' ? 'Folder' : 'Content'}
                </span>
              </button>
            ); })}
          </div>
        )}
      </div>
    </Dialog>
  );
}
