import React from 'react';
import {
  Folder,
  FolderPlus,
  FolderOpen,
  Settings,
  Trash2,
  FolderX,
} from 'lucide-react';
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
  onCreateWorkspace,
  onOpenFolder,
  recentWorkspaces = [],
  onOpenRecent,
  onRemoveRecent,
  onOpenSettings,
}: WelcomePageProps) {
  const hasProjects = recentWorkspaces && recentWorkspaces.length > 0;

  return (
    // Outer scrollable container: spans full window width so scrollbar is at the right edge
    <div className="flex-1 w-full h-full overflow-y-auto select-none bg-github-bg">
      {/* Inner container: matches the exact padding and max-w-6xl of HomePage and CategoryPage */}
      <div className="max-w-6xl mx-auto px-8 py-7 flex flex-col min-h-full">
        {/* Top Header Bar */}
        <div className="flex items-center justify-between pb-4 mb-5 border-b border-github-border/40">
          <div className="flex items-center gap-3">
            {/* <div className="w-7 h-7 rounded-lg bg-github-card border border-github-border flex items-center justify-center text-github-blue font-bold text-xs shadow-sm">
              M↓
            </div> */}
            <div>
              <span className="font-semibold text-github-text text-[30px] tracking-wide">
                Markdown Studio
              </span>
              {/* <span className="block text-[11px] text-github-secondaryText">
                A Standalone Markdown Editor, Viewer & Workspace Manager
              </span> */}
            </div>
          </div>

          {onOpenSettings && (
            <button
              onClick={onOpenSettings}
              className="p-1.5 text-github-secondaryText hover:text-github-text hover:bg-github-secondary rounded-lg transition-colors border border-transparent hover:border-github-border cursor-pointer"
              title="Open Settings"
            >
              <Settings size={17} />
            </button>
          )}
        </div>

        {/* Primary Actions Section: Open Folder and Create Folder */}
        <div className="mb-6">
          {/* <div className="mb-3.5">
            <h1 className="text-xl font-bold text-github-text tracking-tight mb-1">
              Markdown Projects
            </h1>
            <p className="text-github-secondaryText text-xs">
              Open an existing directory or create a new dedicated folder to manage your documents.
            </p>
          </div> */}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5 max-w-xl">
            {/* Primary Action 1: Open Folder */}
            <button
              onClick={onOpenFolder}
              className="flex items-center gap-3 p-3 rounded-xl bg-github-card hover:bg-github-secondary/80 border border-github-border hover:border-github-blue/60 transition-all text-left shadow-sm hover:shadow-md cursor-pointer group active:scale-[0.99]"
            >
              <div className="w-9 h-9 rounded-lg bg-github-blue/10 border border-github-blue/20 flex items-center justify-center text-github-blue group-hover:scale-105 transition-transform flex-shrink-0">
                <FolderOpen size={18} />
              </div>
              <div className="min-w-0 flex-1">
                <div className="text-sm font-semibold text-github-text group-hover:text-github-blue transition-colors">
                  Open Folder
                </div>
                <div className="text-xs text-github-secondaryText truncate">
                  Select an existing folder on disk
                </div>
              </div>
            </button>

            {/* Primary Action 2: Create Folder */}
            <button
              onClick={onCreateWorkspace}
              className="flex items-center gap-3 p-3 rounded-xl bg-github-card hover:bg-github-secondary/80 border border-github-border hover:border-github-green/60 transition-all text-left shadow-sm hover:shadow-md cursor-pointer group active:scale-[0.99]"
            >
              <div className="w-9 h-9 rounded-lg bg-github-green/10 border border-github-green/20 flex items-center justify-center text-github-successText group-hover:scale-105 transition-transform flex-shrink-0">
                <FolderPlus size={18} />
              </div>
              <div className="min-w-0 flex-1">
                <div className="text-sm font-semibold text-github-text group-hover:text-github-successText transition-colors">
                  Create Folder
                </div>
                <div className="text-xs text-github-secondaryText truncate">
                  Create a new project folder
                </div>
              </div>
            </button>
          </div>
        </div>

        {/* Your Projects Section */}
        <div className="flex-1 flex flex-col">
          <div className="flex items-center justify-between pb-2.5 mb-3.5 border-b border-github-border/40">
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-semibold text-github-text tracking-tight uppercase tracking-wider text-xs">
                Your Projects
              </h2>
              {hasProjects && (
                <span className="text-[11px] bg-github-card border border-github-border text-github-secondaryText px-2 py-0.2 rounded-full font-medium">
                  {recentWorkspaces.length}
                </span>
              )}
            </div>
            {hasProjects && (
              <span className="text-[11px] text-github-muted">
                Click a project box to open
              </span>
            )}
          </div>

          {hasProjects ? (
            /* Project Boxes Grid */
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5 pb-6">
              {recentWorkspaces.map((project) => (
                <div
                  key={project.path}
                  onClick={() => onOpenRecent(project.path)}
                  className="flex flex-col justify-between p-3.5 rounded-xl bg-github-card hover:bg-github-cardHover border border-github-border hover:border-github-blue/60 transition-all cursor-pointer group shadow-sm hover:shadow-md"
                >
                  <div className="flex items-start justify-between gap-3 mb-2.5">
                    <div className="flex items-center gap-2.5 min-w-0">
                      <div className="w-7 h-7 rounded-lg bg-github-card border border-github-border flex items-center justify-center text-github-blue flex-shrink-0 group-hover:bg-github-blue/10 transition-colors">
                        <Folder size={16} />
                      </div>
                      <div className="min-w-0">
                        <h3 className="text-sm font-semibold text-github-text group-hover:text-github-blue transition-colors truncate">
                          {project.name}
                        </h3>
                      </div>
                    </div>

                    <div className="flex items-center gap-2 flex-shrink-0">
                      {/* Availability status badge */}
                      <span className="inline-flex items-center gap-1 text-[11px] font-medium text-github-secondaryText bg-github-selected border border-github-border px-2 py-0.5 rounded-full">
                        <span className="w-1.5 h-1.5 rounded-full bg-github-muted animate-pulse" />
                        Available
                      </span>

                      {/* Remove from projects list button */}
                      {/* {onRemoveRecent && (
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            onRemoveRecent(project.path);
                          }}
                          className="opacity-0 group-hover:opacity-100 p-1 text-github-muted hover:text-github-dangerText rounded transition-opacity cursor-pointer"
                          title="Remove from projects list"
                        >
                          <Trash2 size={13} />
                        </button>
                      )} */}
                    </div>
                  </div>

                  {/* Absolute folder path */}
                  <div className="mt-auto">
                    <div
                      className="text-xs text-github-secondaryText font-mono bg-github-card px-2.5 py-1.5 rounded border border-github-border/40 truncate select-all"
                      title={project.path}
                    >
                      {project.path}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            /* Simple Empty State */
            <div className="flex-1 flex flex-col items-center justify-center py-12 px-4 text-center bg-github-card/40 border border-dashed border-github-border rounded-xl">
              <div className="w-12 h-12 rounded-xl bg-github-card border border-github-border flex items-center justify-center mb-3 text-github-muted shadow-inner">
                <FolderX size={22} strokeWidth={1.5} />
              </div>
              <h3 className="text-sm font-semibold text-github-text mb-1">
                No projects registered yet
              </h3>
              <p className="text-github-secondaryText text-xs max-w-sm mb-5 leading-relaxed">
                Folders you open or create will be displayed here as quick-access projects with their absolute filesystem paths.
              </p>
              <div className="flex items-center gap-3">
                <button
                  onClick={onOpenFolder}
                  className="flex items-center gap-2 bg-github-card hover:bg-github-secondary text-github-text border border-github-border text-xs font-medium py-2 px-3 rounded-lg transition-colors cursor-pointer"
                >
                  <FolderOpen size={14} className="text-github-secondaryText" />
                  <span>Open Folder</span>
                </button>
                <button
                  onClick={onCreateWorkspace}
                  className="flex items-center gap-2 bg-github-primaryButton hover:bg-github-primaryButtonHover text-github-primaryButtonText text-xs font-semibold py-2 px-3 rounded-lg transition-colors cursor-pointer"
                >
                  <FolderPlus size={14} />
                  <span>Create Folder</span>
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="mt-auto pt-4 text-center text-xs text-github-muted border-t border-github-border/20">
          Markdown Studio · Standalone Native Desktop Application
        </div>
      </div>
    </div>
  );
}
