import { useState } from 'react';
import { Dialog } from '../common/Dialog';
import { Button } from '../common/Button';
import { PythonApi } from '../../services/python-api';

interface RenameDialogProps {
  isOpen: boolean;
  onClose: () => void;
  itemPath: string;
  itemName: string;
  isFile: boolean;
  onRenamed: (newPath: string) => void;
}

export function RenameDialog({
  isOpen,
  onClose,
  itemPath,
  itemName,
  isFile,
  onRenamed,
}: RenameDialogProps) {
  const [name, setName] = useState(itemName);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleRename = async () => {
    if (!name.trim()) { setError('Name is required.'); return; }
    if (name.trim() === itemName) { onClose(); return; }
    setError('');
    setLoading(true);
    try {
      const res = await PythonApi.renameItem(itemPath, name.trim(), isFile);
      if (res.success && res.new_path) {
        onRenamed(res.new_path);
        onClose();
      } else {
        setError(res.error || 'Failed to rename.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <Dialog isOpen={isOpen} onClose={onClose} title={`Rename ${isFile ? 'File' : 'Folder'}`}>
      <div className="space-y-4">
        <div>
          <label className="block text-xs font-medium text-github-secondaryText uppercase tracking-wide mb-1.5">
            New Name
          </label>
          <input
            autoFocus
            className="w-full bg-github-bg border border-github-border rounded-md px-3 py-2 text-github-text text-sm focus:outline-none focus:ring-1 focus:ring-github-blue focus:border-github-blue"
            value={name}
            onChange={e => setName(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleRename()}
            onFocus={e => {
              if (isFile) {
                const dot = name.lastIndexOf('.');
                if (dot > 0) e.target.setSelectionRange(0, dot);
              } else {
                e.target.select();
              }
            }}
          />
        </div>
        {error && <p className="text-github-dangerText text-xs">{error}</p>}
        <div className="flex justify-end gap-2 pt-1">
          <Button variant="ghost" onClick={onClose}>Cancel</Button>
          <Button variant="primary" onClick={handleRename} disabled={loading}>
            {loading ? 'Renaming…' : 'Rename'}
          </Button>
        </div>
      </div>
    </Dialog>
  );
}
