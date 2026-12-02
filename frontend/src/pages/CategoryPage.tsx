import React, { useState } from 'react';
import {
  Search,
  FolderPlus,
  FilePlus,
  ArrowLeft,
  ArrowUpDown,
  Folder,
  FileText,
  FolderOpen,
} from 'lucide-react';
import { BreadcrumbItem, FileItem } from '../types';
import { Breadcrumb } from '../components/layout/Breadcrumb';
import { FileListItem } from '../components/explorer/FileListItem';

interface CategoryPageProps {
  folderName: string;
  folderPath: string;
  breadcrumbs: BreadcrumbItem[];
  items: FileItem[];
  fileCount: number;
  folderCount: number;
  sortBy: string;
  sortOptions: Record<string, string>;
  onNavigateBreadcrumb: (path: string) => void;
  onGoBack: () => void;
  onOpenFile: (path: string) => void;
  onOpenFolder: (path: string) => void;
  onNewFile: () => void;
  onNewFolder: () => void;
  onRename: (item: FileItem) => void;
  onDelete: (item: FileItem) => void;
  onDuplicate: (item: FileItem) => void;
  onCopyPath: (item: FileItem) => void;
  onReveal: (item: FileItem) => void;
  onChangeSort: (sortBy: string) => void;
}

export function CategoryPage({
  folderName,
  folderPath,
  breadcrumbs,
  items,
  fileCount,
  folderCount,
  sortBy,
  sortOptions,
  onNavigateBreadcrumb,
  onGoBack,
  onOpenFile,
  onOpenFolder,
  onNewFile,
  onNewFolder,
  onRename,
  onDelete,
  onDuplicate,
  onCopyPath,
  onReveal,
  onChangeSort,
}: CategoryPageProps) {
  const [filterText, setFilterText] = useState('');

  // Filter items by search text
  const filteredItems = items.filter((item) =>
    item.name.toLowerCase().includes(filterText.toLowerCase())
  );

  // Separate subfolders and markdown files so folders are prominently grouped on top
  const subfolders = filteredItems.filter((i) => i.is_directory);
  const markdownFiles = filteredItems.filter((i) => !i.is_directory);

  return (
    <div className="flex-1 flex flex-col h-full bg-github-bg overflow-y-auto px-8 py-7 select-none max-w-6xl mx-auto w-full">
      {/* Top Breadcrumb Navigation */}
      <div className="mb-4">
        <Breadcrumb items={breadcrumbs} onNavigate={onNavigateBreadcrumb} onBack={onGoBack} />
      </div>

      {/* Category Title & Action Buttons */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 mb-6 border-b border-github-border/50 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-github-text tracking-tight flex items-center gap-2.5">
            <Folder size={24} className="text-github-blue" />
            <span>{folderName}</span>
          </h1>
          <div className="text-xs text-github-muted mt-1">
            {fileCount} {fileCount === 1 ? 'file' : 'files'} · {folderCount} {folderCount === 1 ? 'subfolder' : 'subfolders'}
          </div>
        </div>

        <div className="flex items-center gap-2">
          {/* New Markdown File */}
          <button
            onClick={onNewFile}
            className="flex items-center gap-1.5 bg-github-primaryButton hover:bg-github-primaryButtonHover text-github-primaryButtonText text-xs font-semibold px-3.5 py-2 rounded-lg transition-colors shadow-sm cursor-pointer"
            title="Create a new Markdown file in this folder"
          >
            <FilePlus size={14} />
            <span>New File</span>
          </button>

          {/* New Subfolder */}
          <button
            onClick={onNewFolder}
            className="flex items-center gap-1.5 bg-github-secondary hover:bg-github-hover text-github-text border border-github-border text-xs font-medium px-3.5 py-2 rounded-lg transition-colors cursor-pointer"
            title="Create a new subfolder in this folder"
          >
            <FolderPlus size={14} className="text-github-secondaryText" />
            <span>New Subfolder</span>
          </button>
        </div>
      </div>

      {/* Filter and Sorting Bar */}
      <div className="flex items-center gap-3 mb-5">
        <div className="flex-1 relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-github-muted" />
          <input
            type="text"
            className="w-full bg-github-card border border-github-border rounded-lg pl-9 pr-3 py-1.5 text-xs text-github-text placeholder-github-muted focus:outline-none focus:border-github-blue focus:ring-1 focus:ring-github-blue"
            placeholder={`Filter in ${folderName}...`}
            value={filterText}
            onChange={(e) => setFilterText(e.target.value)}
          />
        </div>

        <div className="flex items-center gap-1.5 bg-github-card border border-github-border rounded-lg px-2.5 py-1">
          <ArrowUpDown size={13} className="text-github-muted" />
          <select
            value={sortBy}
            onChange={(e) => onChangeSort(e.target.value)}
            className="bg-transparent text-xs text-github-text focus:outline-none cursor-pointer"
          >
            {Object.entries(sortOptions).map(([key, label]) => (
              <option key={key} value={key} className="bg-github-card text-github-text">
                {label}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Table Header */}
      <div className="flex items-center justify-between text-xs font-semibold text-github-muted uppercase tracking-wider py-2 border-b border-github-border mb-1 px-1">
        <span>NAME</span>
        <span>LAST MODIFIED</span>
      </div>

      {/* Items Container */}
      <div className="flex-1 overflow-y-auto divide-y divide-github-border/30">
        {filteredItems.length > 0 ? (
          [...subfolders, ...markdownFiles].map((item) => (
            <FileListItem
              key={item.path}
              item={item}
              onClick={() => (item.is_directory ? onOpenFolder(item.path) : onOpenFile(item.path))}
              onRename={() => onRename(item)}
              onDelete={() => onDelete(item)}
              onDuplicate={() => onDuplicate(item)}
              onCopyPath={() => onCopyPath(item)}
              onReveal={() => onReveal(item)}
            />
          ))
        ) : (
          <div className="py-16 text-center text-github-muted">
            <Folder size={32} className="mx-auto mb-3 opacity-40 text-github-secondaryText" />
            <div className="text-sm font-medium text-github-secondaryText">
              {filterText ? 'No matching items found.' : 'This category is empty.'}
            </div>
            <p className="text-xs text-github-muted mt-1">
              Create a new markdown file or subfolder using the buttons above.
            </p>
          </div>
        )}
      </div>

      {/* Footer info */}
      <div className="pt-4 text-center text-[11px] text-github-muted border-t border-github-border/20 mt-4">
        {folderPath}
      </div>
    </div>
  );
}
