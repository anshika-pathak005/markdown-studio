import ThemedSelect from "../components/common/ThemedSelect";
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
import type { BreadcrumbItem, FileItem } from '../types';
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
    <div className="flex-1 flex flex-col h-full min-h-0 bg-github-bg overflow-y-auto px-8 py-7 select-none w-full studio-folder-page">
      {/* Top Breadcrumb Navigation */}
      <div className="mb-4">
        <Breadcrumb items={breadcrumbs} onNavigate={onNavigateBreadcrumb} onBack={onGoBack} />
      </div>

      {/* Category Title & Action Buttons */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 mb-6 border-b border-github-border/50 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-github-text tracking-tight flex items-center gap-2.5">
            <Folder size={24} className="text-github-secondaryText" />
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
            className="flex items-center gap-1.5 bg-github-card hover:bg-github-hover text-github-text border border-github-border text-xs font-semibold px-3.5 py-2 rounded-lg transition-colors shadow-sm cursor-pointer"
            title="Create a new Markdown file in this folder"
          >
            <FilePlus size={14} />
            <span>New File</span>
          </button>

          {/* New Folder */}
          <button
            onClick={onNewFolder}
            className="flex items-center gap-1.5 studio-purple-button text-xs font-medium px-3.5 py-2 rounded-lg transition-colors cursor-pointer"
            title="Create a new subfolder in this folder"
          >
            <FolderPlus size={14} className="text-github-secondaryText" />
            <span>New Folder</span>
          </button>
        </div>
      </div>

      <div className="flex items-center justify-end gap-2 mb-3"><input aria-label="Filter files" placeholder="Filter files..." value={filterText} onChange={e=>setFilterText(e.target.value)} className="bg-github-card border border-github-border rounded px-3 py-1 text-xs"/><ThemedSelect aria-label="Sort files" value={sortBy} onChange={e=>onChangeSort(e.target.value)} className="bg-github-card border border-github-border rounded px-2 py-1 text-xs">{Object.entries(sortOptions).map(([key,label])=><option key={key} value={key}>{label}</option>)}</ThemedSelect></div>
      <div className="studio-file-table shrink-0">
      <div className="studio-file-grid studio-file-header"><span>Name</span><span>Type</span><span>Last Modified</span><span/></div>
      {/* Items Container */}
      <div className="divide-y divide-github-border/30">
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

      </div>
      {/* Footer info */}
      <div className="mt-auto pt-4 text-right text-[11px] text-github-muted border-t border-github-border/20">
        {folderCount + fileCount} items
      </div>
    </div>
  );
}
