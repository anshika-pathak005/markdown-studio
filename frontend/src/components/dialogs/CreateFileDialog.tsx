import { useState } from 'react';
import { Dialog } from '../common/Dialog';
import { Button } from '../common/Button';
import { PythonApi } from '../../services/python-api';
import { DocumentData, BreadcrumbItem } from '../../types';
import { ChevronDown, Folder } from 'lucide-react';

interface CreateFileDialogProps {
  isOpen: boolean;
  onClose: () => void;
  currentFolderPath: string;
  currentFolderName: string;
  templates: string[];
  onCreated: (doc: DocumentData, breadcrumbs: BreadcrumbItem[]) => void;
}

export function CreateFileDialog({
  isOpen,
  onClose,
  currentFolderPath,
  currentFolderName,
  templates,
  onCreated,
}: CreateFileDialogProps) {
  const [name, setName] = useState('');
  const [template, setTemplate] = useState(templates[0] || 'Blank Document');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleCreate = async () => {
    let fileName = name.trim();
    if (!fileName) { setError('File name is required.'); return; }
    if (!fileName.endsWith('.md')) fileName += '.md';
    setError('');
    setLoading(true);
    try {
      const res = await PythonApi.createFile(fileName, currentFolderPath, template);
      if (res.success && res.document) {
        onCreated({ ...res.document, is_new: true }, res.breadcrumbs || []);
        setName('');
        onClose();
      } else {
        setError(res.error || 'Failed to create file.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <Dialog isOpen={isOpen} onClose={onClose} title="Create New File">
      <div className="space-y-4">
        <div>
          <label className="block text-xs font-medium text-github-secondaryText uppercase tracking-wide mb-1.5">
            File Name
          </label>
          <input
            autoFocus
            className="w-full bg-github-bg border border-github-border rounded-md px-3 py-2 text-github-text text-sm focus:outline-none focus:ring-1 focus:ring-github-blue focus:border-github-blue placeholder-github-muted"
            placeholder="document.md"
            value={name}
            onChange={e => setName(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleCreate()}
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-github-secondaryText uppercase tracking-wide mb-1.5">
            Save Location
          </label>
          <div className="flex items-center gap-2 bg-github-bg border border-github-border rounded-md px-3 py-2">
            <Folder size={14} className="text-github-muted flex-shrink-0" />
            <span className="text-github-text text-sm flex-1 truncate">{currentFolderName}</span>
            <ChevronDown size={14} className="text-github-muted flex-shrink-0" />
          </div>
        </div>
        <div>
          <label className="block text-xs font-medium text-github-secondaryText uppercase tracking-wide mb-1.5">
            Template
          </label>
          <select
            className="w-full bg-github-bg border border-github-border rounded-md px-3 py-2 text-github-text text-sm focus:outline-none focus:ring-1 focus:ring-github-blue"
            value={template}
            onChange={e => setTemplate(e.target.value)}
          >
            {templates.map(t => (
              <option key={t} value={t}>{t}</option>
            ))}
          </select>
        </div>
        {error && <p className="text-github-dangerText text-xs">{error}</p>}
        <div className="flex justify-end gap-2 pt-1">
          <Button variant="ghost" onClick={onClose}>Cancel</Button>
          <Button variant="primary" onClick={handleCreate} disabled={loading}>
            {loading ? 'Creating…' : 'Create File'}
          </Button>
        </div>
      </div>
    </Dialog>
  );
}
