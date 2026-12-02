import { useState } from 'react';
import { Dialog } from '../common/Dialog';
import { Button } from '../common/Button';
import { PythonApi } from '../../services/python-api';
import { Folder } from 'lucide-react';

interface CreateFolderDialogProps {
  isOpen: boolean;
  onClose: () => void;
  currentFolderPath: string;
  currentFolderName: string;
  onCreated: () => void;
}

export function CreateFolderDialog({
  isOpen,
  onClose,
  currentFolderPath,
  currentFolderName,
  onCreated,
}: CreateFolderDialogProps) {
  const [name, setName] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleCreate = async () => {
    if (!name.trim()) { setError('Folder name is required.'); return; }
    setError('');
    setLoading(true);
    try {
      const res = await PythonApi.createFolder(name.trim(), currentFolderPath);
      if (res.success) {
        onCreated();
        setName('');
        onClose();
      } else {
        setError(res.error || 'Failed to create folder.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <Dialog isOpen={isOpen} onClose={onClose} title="Create New Folder">
      <div className="space-y-4">
        <div>
          <label className="block text-xs font-medium text-github-secondaryText uppercase tracking-wide mb-1.5">
            Folder Name
          </label>
          <input
            autoFocus
            className="w-full bg-github-bg border border-github-border rounded-md px-3 py-2 text-github-text text-sm focus:outline-none focus:ring-1 focus:ring-github-blue focus:border-github-blue placeholder-github-muted"
            placeholder="New Folder"
            value={name}
            onChange={e => setName(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleCreate()}
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-github-secondaryText uppercase tracking-wide mb-1.5">
            Location
          </label>
          <div className="flex items-center gap-2 bg-github-bg border border-github-border rounded-md px-3 py-2">
            <Folder size={14} className="text-github-muted flex-shrink-0" />
            <span className="text-github-text text-sm flex-1 truncate">{currentFolderName}</span>
          </div>
        </div>
        {error && <p className="text-github-dangerText text-xs">{error}</p>}
        <div className="flex justify-end gap-2 pt-1">
          <Button variant="ghost" onClick={onClose}>Cancel</Button>
          <Button variant="primary" onClick={handleCreate} disabled={loading}>
            {loading ? 'Creating…' : 'Create Folder'}
          </Button>
        </div>
      </div>
    </Dialog>
  );
}
