import { useState, useEffect } from 'react';
import { Dialog } from '../common/Dialog';
import { Button } from '../common/Button';
import { PythonApi } from '../../services/python-api';
import type { Workspace } from '../../types';
import { Folder } from 'lucide-react';

interface CreateWorkspaceDialogProps {
  isOpen: boolean;
  onClose: () => void;
  onCreated: (workspace: Workspace) => void;
  defaultLocation?: string;
}

export function CreateWorkspaceDialog({
  isOpen,
  onClose,
  onCreated,
  defaultLocation = '',
}: CreateWorkspaceDialogProps) {
  const [name, setName] = useState('');
  const [location, setLocation] = useState(defaultLocation);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (isOpen) {
      setError('');
      setName('');
      setLocation(defaultLocation || '');
    }
  }, [isOpen, defaultLocation]);

  const handleBrowse = async () => {
    const path = await PythonApi.browseFolder(location || undefined);
    if (path) {
      setLocation(path);
      setError('');
    }
  };

  const handleCreate = async () => {
    if (!name.trim()) {
      setError('Folder name is required.');
      return;
    }
    if (!location.trim()) {
      setError('Please select a parent location.');
      return;
    }
    setError('');
    setLoading(true);
    try {
      const res = await PythonApi.createWorkspace(name.trim(), location.trim());
      if (res.success && res.workspace) {
        onCreated(res.workspace);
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
    <Dialog isOpen={isOpen} onClose={onClose} title="Create Folder">
      <div className="space-y-4">
        <div>
          <label className="block text-xs font-medium text-github-secondaryText uppercase tracking-wide mb-1.5">
            Folder Name
          </label>
          <input
            autoFocus
            className="w-full bg-github-bg border border-github-border rounded-md px-3 py-2 text-github-text text-sm focus:outline-none focus:ring-1 focus:ring-github-blue focus:border-github-blue placeholder-github-muted"
            placeholder="e.g. My Notes"
            value={name}
            onChange={(e) => {
              setName(e.target.value);
              if (error) setError('');
            }}
            onKeyDown={(e) => e.key === 'Enter' && handleCreate()}
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-github-secondaryText uppercase tracking-wide mb-1.5">
            Parent Location
          </label>
          <div className="flex gap-2">
            <div className="flex-1 flex items-center gap-2 bg-github-bg border border-github-border rounded-md px-3 py-2 text-sm">
              <Folder size={15} className="text-github-muted flex-shrink-0" />
              <input
                className="flex-1 bg-transparent text-github-text focus:outline-none placeholder-github-muted text-xs"
                placeholder="Click Browse to select directory..."
                value={location}
                onChange={(e) => {
                  setLocation(e.target.value);
                  if (error) setError('');
                }}
              />
            </div>
            <Button variant="outline" size="md" onClick={handleBrowse} className="flex-shrink-0">
              Browse...
            </Button>
          </div>
          <p className="text-[11px] text-github-muted mt-1.5">
            A new folder will be created at this location and registered as a project.
          </p>
        </div>

        {error && (
          <div className="bg-github-selected border border-github-border text-github-dangerText text-xs px-3 py-2 rounded-md">
            {error}
          </div>
        )}

        <div className="flex justify-end gap-2 pt-2 border-t border-github-border/40">
          <Button variant="ghost" onClick={onClose} disabled={loading}>
            Cancel
          </Button>
          <Button variant="primary" onClick={handleCreate} disabled={loading}>
            {loading ? 'Creating…' : 'Create Folder'}
          </Button>
        </div>
      </div>
    </Dialog>
  );
}
