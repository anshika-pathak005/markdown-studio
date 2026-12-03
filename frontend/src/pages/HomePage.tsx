import React from 'react';
import {
  Search,
  FolderPlus,
  FilePlus,
  FolderOpen,
  Settings,
  Folder,
  FileText,
  ChevronRight,
  ArrowLeft,
  Plus,
  Inbox,
} from 'lucide-react';
import type { Workspace, CategoryInfo, RecentFile } from '../types';
import { CategoryCard } from '../components/workspace/CategoryCard';

interface HomePageProps {
  workspace: Workspace;
  recentFiles?: RecentFile[];
  onOpenCategory: (categoryPath: string) => void;
  onOpenFile: (filePath: string) => void;
  onSearch: () => void;
  onNewCategory: () => void;
  onImportFolder: () => void;
  onNewFile: () => void;
  onBackToProjects: () => void;
  onOpenSettings: () => void;
  onRenameCategory?: (category: CategoryInfo) => void;
  onDeleteCategory?: (category: CategoryInfo) => void;
  onRevealCategory?: (category: CategoryInfo) => void;
  onRevealWorkspace?: () => void;
}

export function HomePage({
  workspace,
  recentFiles = [],
  onOpenCategory,
  onOpenFile,
  onSearch,
  onNewCategory,
  onImportFolder,
  onNewFile,
  onBackToProjects,
  onOpenSettings,
  onRenameCategory,
  onDeleteCategory,
  onRevealCategory,
  onRevealWorkspace,
}: HomePageProps) {
  const categories = workspace.categories || [];
  const rootFiles = workspace.root_files || [];
  const isEmptyProject = categories.length === 0 && rootFiles.length === 0;

  return (
    // Outer scrollable container: spans full window width with no horizontal padding
    // so vertical scrollbar is attached to the extreme right edge of the application window.
    <div className="flex-1 w-full h-full overflow-y-auto select-none bg-github-bg">
      {/* Inner container: keeps centered layout with max-w-6xl and px-8 */}
      <div className="max-w-6xl mx-auto px-8 py-7 flex flex-col min-h-full">
        {/* Navigation Breadcrumb / Back to Projects */}
        <div className="flex items-center gap-2 mb-4">
          <button
            onClick={onBackToProjects}
            className="flex items-center gap-1.5 text-xs font-medium text-github-secondaryText hover:text-github-text hover:bg-github-secondary px-2.5 py-1.5 rounded-md transition-colors cursor-pointer border border-transparent hover:border-github-border"
            title="Return to Your Projects"
          >
            <ArrowLeft size={14} />
            <span>Your Projects</span>
          </button>
          <span className="text-github-muted text-xs">/</span>
          <span className="text-xs text-github-muted truncate font-mono">
            {workspace.name}
          </span>
        </div>

        {/* Top Header / Project Identity Bar */}
        <div className="flex flex-col md:flex-row md:items-center justify-between pb-6 mb-8 border-b border-github-border/50 gap-4">
          <div>
            <div className="flex items-center gap-2 mb-1.5">
              <span className="text-[11px] font-semibold px-2 py-0.5 rounded bg-github-card text-github-secondaryText border border-github-border uppercase tracking-wide">
                Project Folder
              </span>
              <span
                className="text-xs text-github-muted truncate max-w-md cursor-pointer hover:text-github-text transition-colors"
                title={`${workspace.path} (Click to reveal in File Explorer)`}
                onClick={onRevealWorkspace}
              >
                {workspace.path}
              </span>
            </div>
            <h1 className="text-2xl font-bold text-github-text tracking-tight flex items-center gap-2">
              <span>{workspace.display_name || workspace.name}</span>
            </h1>
          </div>

          {/* Action Buttons Toolbar */}
          <div className="flex items-center flex-wrap gap-2">
            {/* New Category */}
            <button
              onClick={onNewCategory}
              className="flex items-center gap-1.5 bg-github-primaryButton hover:bg-github-primaryButtonHover text-github-primaryButtonText text-xs font-semibold px-3.5 py-2 rounded-lg transition-colors shadow-sm cursor-pointer"
              title="Create a new folder category in this project"
            >
              <FolderPlus size={15} />
              <span>New Category</span>
            </button>

            {/* Open / Import Folder */}
            <button
              onClick={onImportFolder}
              className="flex items-center gap-1.5 bg-github-secondary hover:bg-github-hover text-github-text border border-github-border text-xs font-medium px-3 py-2 rounded-lg transition-colors cursor-pointer"
              title="Select an existing folder to add as a category"
            >
              <FolderOpen size={15} className="text-github-secondaryText" />
              <span>Open Folder</span>
            </button>

            {/* New File */}
            <button
              onClick={onNewFile}
              className="flex items-center gap-1.5 bg-github-secondary hover:bg-github-hover text-github-text border border-github-border text-xs font-medium px-3 py-2 rounded-lg transition-colors cursor-pointer"
              title="Create a new markdown file in this project root"
            >
              <FilePlus size={15} className="text-github-secondaryText" />
              <span>New File</span>
            </button>

            <div className="h-5 w-px bg-github-border mx-1 hidden sm:block" />

            {/* Search */}
            <button
              onClick={onSearch}
              className="p-2 text-github-secondaryText hover:text-github-text hover:bg-github-secondary rounded-lg transition-colors border border-transparent hover:border-github-border cursor-pointer"
              title="Search project files and content"
            >
              <Search size={16} />
            </button>

            {/* Settings */}
            <button
              onClick={onOpenSettings}
              className="p-2 text-github-secondaryText hover:text-github-text hover:bg-github-secondary rounded-lg transition-colors border border-transparent hover:border-github-border cursor-pointer"
              title="Open application settings"
            >
              <Settings size={16} />
            </button>
          </div>
        </div>

        {/* Content Area */}
        {isEmptyProject ? (
          /* Empty Project State */
          <div className="flex-1 flex flex-col items-center justify-center p-12 text-center bg-github-card/40 border border-dashed border-github-border rounded-xl my-6">
            <div className="w-14 h-14 rounded-2xl bg-github-card border border-github-border flex items-center justify-center mb-4 text-github-muted">
              <Inbox size={28} strokeWidth={1.5} />
            </div>
            <h3 className="text-base font-semibold text-github-text mb-1">
              This project folder is empty
            </h3>
            <p className="text-github-secondaryText text-xs max-w-sm mb-6 leading-relaxed">
              Organize your markdown files by creating subfolder categories, or create markdown files directly in this project.
            </p>
            <div className="flex items-center justify-center gap-3">
              <button
                onClick={onNewCategory}
                className="flex items-center gap-1.5 bg-github-primaryButton hover:bg-github-primaryButtonHover text-github-primaryButtonText text-xs font-semibold px-4 py-2 rounded-lg transition-colors cursor-pointer shadow-sm"
              >
                <FolderPlus size={14} />
                <span>New Category</span>
              </button>
              <button
                onClick={onNewFile}
                className="flex items-center gap-1.5 bg-github-secondary hover:bg-github-hover text-github-text border border-github-border text-xs font-medium px-4 py-2 rounded-lg transition-colors cursor-pointer"
              >
                <FilePlus size={14} className="text-github-secondaryText" />
                <span>New File</span>
              </button>
            </div>
          </div>
        ) : (
          <div className="space-y-8 pb-10">
            {/* Categories Section (Subfolders on disk) */}
            <div>
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-2">
                  <span className="text-xl font-semibold text-github-text">
                    Folders
                  </span>
                  <span className="text-xs bg-github-card border border-github-border text-github-secondaryText px-2 py-0.5 rounded-full font-medium">
                    {categories.length}
                  </span>
                </div>

                <button
                  onClick={onNewCategory}
                  className="text-xs text-github-blue hover:underline flex items-center gap-1 font-medium cursor-pointer"
                >
                  <Plus size={13} />
                  <span>Add Category</span>
                </button>
              </div>

              {categories.length > 0 ? (
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                  {categories.map((cat) => (
                    <CategoryCard
                      key={cat.path}
                      category={cat}
                      onClick={() => onOpenCategory(cat.path)}
                      onRename={() => onRenameCategory && onRenameCategory(cat)}
                      onDelete={() => onDeleteCategory && onDeleteCategory(cat)}
                      onReveal={() => onRevealCategory && onRevealCategory(cat)}
                    />
                  ))}
                </div>
              ) : (
                <div className="p-6 text-center bg-github-card/40 border border-github-border rounded-xl text-xs text-github-muted">
                  No categories in this project yet. Use "New Category" to create a subfolder.
                </div>
              )}
            </div>

            {recentFiles.length > 0 && <section>
              <h2 className="text-xl font-semibold text-github-text mb-3">Recently Opened</h2>
              <div className="rounded-xl border border-github-border bg-github-card overflow-hidden">
                {recentFiles.slice(0, 5).map(file => <button key={file.path} onClick={() => onOpenFile(file.path)} className="w-full flex items-center gap-3 px-4 py-3 text-left border-b last:border-b-0 border-github-border hover:bg-github-selected"><FileText size={16} className="text-github-secondaryText"/><span className="truncate">{file.name}</span></button>)}
              </div>
            </section>}
            {/* Root Markdown Files (if any exist directly in the project root) */}
            {rootFiles.length > 0 && (
              <div>
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xl font-semibold text-github-text">
                    ROOT FILES ({rootFiles.length})
                  </span>
                </div>
                <div className="bg-github-card border border-github-border rounded-xl divide-y divide-github-border/40 overflow-hidden shadow-sm">
                  {rootFiles.map((file) => (
                    <div
                      key={file.path}
                      onClick={() => onOpenFile(file.path)}
                      className="flex items-center justify-between px-4 py-3 hover:bg-github-secondary/40 cursor-pointer transition-colors group"
                    >
                      <div className="flex items-center gap-3 min-w-0">
                        <FileText size={16} className="text-github-blue flex-shrink-0" />
                        <span className="text-sm text-github-text font-medium truncate">
                          {file.name}
                        </span>
                      </div>
                      <div className="flex items-center gap-3 text-xs text-github-muted flex-shrink-0">
                        <span>{file.modified_str}</span>
                        <ChevronRight
                          size={14}
                          className="text-github-muted group-hover:text-github-text transition-colors"
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
