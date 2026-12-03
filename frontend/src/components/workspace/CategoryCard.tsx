import React, { useState } from 'react';
import { MoreVertical, FileText } from 'lucide-react';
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
        className="w-full text-left bg-github-card border border-github-border rounded-xl p-5 hover:bg-github-cardHover hover:border-github-blue/60 transition-all duration-150 cursor-pointer group shadow-sm flex flex-col justify-between min-h-[170px] relative"
      >
        <div className="flex items-start justify-center gap-3 mb-3">
          <div className="studio-folder-art" aria-hidden="true"><span /></div>

          <button
            onClick={handleMoreClick}
            className="absolute top-3 right-3 text-github-muted hover:text-github-text p-1 rounded-md opacity-0 group-hover:opacity-100 transition-opacity"
            title="Options"
          >
            <MoreVertical size={15} />
          </button>
        </div>

        <div>
          <div className="font-semibold text-github-text text-base mb-1 truncate text-center">
            {category.name}
          </div>

          <div className="flex items-center justify-center flex-wrap gap-2 text-xs text-github-secondaryText">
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
              <span className="text-github-muted hidden sm:inline">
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
