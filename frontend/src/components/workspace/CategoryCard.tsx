import React, { useState } from 'react';
import { Folder, MoreVertical, FileText, ExternalLink, Trash2, Edit2 } from 'lucide-react';
import { CategoryInfo } from '../../types';
import { ContextMenu, ContextMenuItem } from '../common/ContextMenu';

interface CategoryCardProps {
  category: CategoryInfo;
  onClick: () => void;
  onRename?: () => void;
  onDelete?: () => void;
  onReveal?: () => void;
}

export function CategoryCard({ category, onClick, onRename, onDelete, onReveal }: CategoryCardProps) {
  const [menuPos, setMenuPos] = useState<{ x: number; y: number } | null>(null);

  const contextItems: ContextMenuItem[] = [
    { label: 'Open Folder', onClick },
    ...(onRename ? [{ label: 'Rename Category', onClick: onRename }] : []),
    ...(onReveal ? [{ label: 'Reveal in Explorer', onClick: onReveal }] : []),
    ...(onDelete ? [{ label: 'Delete Category', onClick: onDelete, danger: true, divider: true }] : []),
  ];

  const handleMoreClick = (e: React.MouseEvent) => {
    e.stopPropagation();
    setMenuPos({ x: e.clientX, y: e.clientY });
  };

  return (
    <>
      <div
        onClick={onClick}
        className="w-full text-left bg-github-card border border-github-border rounded-xl p-5 hover:bg-github-cardHover hover:border-github-blue/60 transition-all duration-150 cursor-pointer group shadow-sm flex flex-col justify-between min-h-[120px] relative"
      >
        <div className="flex items-start justify-between gap-3 mb-3">
          <div className="w-10 h-10 rounded-lg bg-github-secondary border border-github-border flex items-center justify-center text-github-blue group-hover:scale-105 transition-transform">
            <Folder size={20} className="text-github-blue" />
          </div>

          <button
            onClick={handleMoreClick}
            className="text-github-muted hover:text-github-text p-1 rounded-md opacity-0 group-hover:opacity-100 transition-opacity"
            title="Options"
          >
            <MoreVertical size={15} />
          </button>
        </div>

        <div>
          <div className="font-semibold text-github-text text-base mb-1 truncate group-hover:text-github-blue transition-colors">
            {category.name}
          </div>

          <div className="flex items-center gap-3 text-xs text-github-secondaryText">
            <span className="flex items-center gap-1">
              <FileText size={12} className="text-github-muted" />
              <span>{category.file_count} {category.file_count === 1 ? 'file' : 'files'}</span>
            </span>
            {category.folder_count !== undefined && category.folder_count > 0 && (
              <span className="text-github-muted">
                · {category.folder_count} {category.folder_count === 1 ? 'subfolder' : 'subfolders'}
              </span>
            )}
            {category.modified_str && (
              <span className="text-github-muted hidden sm:inline ml-auto">
                {category.modified_str}
              </span>
            )}
          </div>
        </div>
      </div>

      {menuPos && (
        <ContextMenu
          items={contextItems}
          position={menuPos}
          onClose={() => setMenuPos(null)}
        />
      )}
    </>
  );
}
