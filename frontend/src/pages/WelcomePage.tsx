import { FolderPlus, FolderOpen, Settings, FolderX } from 'lucide-react';
import type { RecentWorkspace } from '../types';

interface WelcomePageProps {
  onCreateWorkspace: () => void;
  onOpenFolder: () => void;
  recentWorkspaces: RecentWorkspace[];
  onOpenRecent: (path: string) => void;
  onRemoveRecent?: (path: string) => void;
  onOpenSettings?: () => void;
}

export function WelcomePage({
  onCreateWorkspace, onOpenFolder, recentWorkspaces = [], onOpenRecent, onOpenSettings,
}: WelcomePageProps) {
  return (
    <div className="flex-1 w-full h-full overflow-y-auto select-none bg-github-bg">
      <div className="max-w-6xl mx-auto px-6 sm:px-8 py-7 flex flex-col min-h-full">
        <header className="flex items-center justify-between pb-5 mb-6 border-b border-github-border">
          <div className="flex items-center gap-3">
            <svg width="34" height="30" viewBox="0 0 34 30" fill="none" aria-hidden="true" className="text-github-text">
              <path d="M2 26 12 5l5 10L22 5l10 21h-7l-5-10-3 6-5-10-7 14Z" stroke="currentColor" strokeWidth="2" strokeLinejoin="round" />
            </svg>
            <div>
              <h1 className="text-2xl font-semibold text-github-text tracking-tight">Markdown Studio</h1>
              <p className="text-xs text-github-secondaryText mt-1">Your personal writing workspace</p>
            </div>
          </div>
          {onOpenSettings && <button onClick={onOpenSettings} title="Open Settings" aria-label="Open Settings" className="p-2.5 rounded-lg text-github-secondaryText hover:text-github-text hover:bg-github-selected transition-colors"><Settings size={19} /></button>}
        </header>
        <section className="mb-8">
          <h2 className="text-lg font-semibold text-github-text mb-3">Get started</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-2xl">
            {[{ title: 'Open Folder', description: 'Select an existing folder on disk', Icon: FolderOpen, action: onOpenFolder }, { title: 'Create Folder', description: 'Create a new project folder', Icon: FolderPlus, action: onCreateWorkspace }].map(({ title, description, Icon, action }) => (
              <button key={title} onClick={action} className="flex items-center gap-3 p-4 rounded-xl bg-github-card border border-github-border hover:bg-github-cardHover hover:border-[#7C3AED] transition-colors text-left group">
                <span className="w-10 h-10 rounded-lg bg-github-selected border border-github-border flex items-center justify-center text-github-secondaryText group-hover:text-github-text shrink-0"><Icon size={20} /></span>
                <span className="min-w-0"><span className="block text-sm font-semibold text-github-text">{title}</span><span className="block text-xs text-github-secondaryText mt-1">{description}</span></span>
              </button>
            ))}
          </div>
        </section>
        <section className="flex-1">
          <div className="flex items-center justify-between mb-4 pb-3 border-b border-github-border">
            <div className="flex items-center gap-2"><span className="w-1 h-5 rounded-full bg-[#7C3AED]"/><h2 className="text-xl font-semibold text-github-text">Your Projects</h2><span className="text-xs text-github-secondaryText bg-github-selected rounded-md px-2 py-0.5">{recentWorkspaces.length}</span></div>
            <span className="hidden sm:block text-xs text-github-secondaryText">Select a project to open</span>
          </div>
          {recentWorkspaces.length > 0 ? (
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 pb-8">
              {recentWorkspaces.map(project => (
                <button key={project.path} onClick={() => onOpenRecent(project.path)} title={project.path} className="relative min-w-0 flex flex-col items-center text-center p-4 pt-7 rounded-xl bg-github-card border border-github-border hover:bg-github-cardHover hover:border-[#7C3AED] transition-colors group">
                  <span className="absolute top-3 right-3 flex items-center gap-1 text-[10px] text-github-secondaryText"><span className={`w-1.5 h-1.5 rounded-full ${project.exists ? 'bg-github-secondaryText' : 'border border-github-secondaryText'}`} />{project.exists ? 'Available' : 'Unavailable'}</span>
                  <div className="studio-folder-art" aria-hidden="true"><span /></div>
                  <h3 className="w-full truncate text-sm font-semibold text-github-text mt-2">{project.name}</h3>
                  <span className="w-full truncate text-[11px] text-github-secondaryText mt-2 font-mono">{project.path}</span>
                </button>
              ))}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center py-16 px-4 text-center rounded-xl border border-dashed border-github-border">
              <FolderX size={32} className="text-github-muted mb-4" />
              <h3 className="text-sm font-semibold text-github-text">No projects yet</h3>
              <p className="text-xs text-github-secondaryText mt-2">Open or create a folder to start your workspace.</p>
              <button onClick={onOpenFolder} className="mt-5 px-4 py-2 rounded-lg border border-github-border bg-github-card hover:border-[#7C3AED] text-sm text-github-text">Open Folder</button>
            </div>
          )}
        </section>
        <footer className="mt-auto pt-4 pb-1 text-center text-xs text-github-muted border-t border-github-border">Markdown Studio · Standalone Native Desktop Application</footer>
      </div>
    </div>
  );
}
