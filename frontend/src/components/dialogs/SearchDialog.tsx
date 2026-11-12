import { useState, useEffect } from 'react';
import { Dialog } from '../common/Dialog';
import { SearchResultItem } from '../../types';
import { PythonApi } from '../../services/python-api';
import { Search, FileText, Folder } from 'lucide-react';

interface SearchDialogProps {
  isOpen: boolean;
  onClose: () => void;
  onOpenFile: (path: string) => void;
}

export function SearchDialog({ isOpen, onClose, onOpenFile }: SearchDialogProps) {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<SearchResultItem[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!query.trim() || query.length < 2) {
      setResults([]);
      return;
    }
    const timer = setTimeout(async () => {
      setLoading(true);
      try {
        const r = await PythonApi.searchWorkspace(query);
        setResults(r);
      } finally {
        setLoading(false);
      }
    }, 300);
    return () => clearTimeout(timer);
  }, [query]);

  const handleOpen = (path: string) => {
    onOpenFile(path);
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
            placeholder="Search files and content…"
            value={query}
            onChange={e => setQuery(e.target.value)}
          />
        </div>
        {loading && (
          <div className="text-github-muted text-sm text-center py-4">Searching…</div>
        )}
        {!loading && results.length === 0 && query.length >= 2 && (
          <div className="text-github-muted text-sm text-center py-4">No results found</div>
        )}
        {results.length > 0 && (
          <div className="max-h-72 overflow-y-auto space-y-1">
            {results.map((r, i) => (
              <button
                key={i}
                onClick={() => handleOpen(r.path)}
                className="w-full flex items-start gap-3 px-3 py-2 rounded-md hover:bg-github-secondary text-left transition-colors"
              >
                <FileText size={14} className="text-github-blue mt-0.5 flex-shrink-0" />
                <div className="flex-1 min-w-0">
                  <div className="text-github-text text-sm truncate">{r.name}</div>
                  <div className="text-github-muted text-xs truncate">{r.relative_location}</div>
                  {r.line_text && (
                    <div className="text-github-secondaryText text-xs truncate font-mono mt-0.5">
                      {r.line_number && <span className="text-github-muted mr-1">{r.line_number}:</span>}
                      {r.line_text}
                    </div>
                  )}
                </div>
                <span className="text-github-muted text-xs flex-shrink-0 self-center">
                  {r.match_type === 'filename' ? 'name' : 'content'}
                </span>
              </button>
            ))}
          </div>
        )}
      </div>
    </Dialog>
  );
}
