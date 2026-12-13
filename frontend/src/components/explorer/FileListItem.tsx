import { useState } from 'react';
import { FileText, Folder, MoreHorizontal, ChevronRight } from 'lucide-react';
import type { FileItem } from '../../types';
import { ContextMenu, type ContextMenuItem } from '../common/ContextMenu';

interface FileListItemProps {
  item: FileItem;
  onClick: () => void;
  onRename: () => void;
  onDelete: () => void;
  onDuplicate?: () => void;
  onCopyPath?: () => void;
  onReveal?: () => void;
}

export function FileListItem({
  item,
  onClick,
  onRename,
  onDelete,
  onDuplicate,
  onCopyPath,
  onReveal,
}: FileListItemProps) {
  const [menuPos, setMenuPos] = useState<{ x: number; y: number } | null>(null);

  const contextItems: ContextMenuItem[] = [
    ...(item.is_directory
      ? []
      : [
          {
            label: 'Open',
            onClick,
          },
          ...(onDuplicate ? [{ label: 'Duplicate', onClick: onDuplicate }] : []),
        ]),
    { label: 'Rename', onClick: onRename },
    ...(onCopyPath ? [{ label: 'Copy Path', onClick: onCopyPath }] : []),
    ...(onReveal ? [{ label: 'Reveal in Explorer', onClick: onReveal }] : []),
    { label: 'Delete', onClick: onDelete, danger: true, divider: true },
  ];

  const handleMoreClick = (e: React.MouseEvent) => {
    e.stopPropagation();
    setMenuPos({ x: e.clientX, y: e.clientY });
  };

  return (
    <>
      <div
        className="studio-file-grid group hover:bg-github-secondary/30 cursor-pointer transition-colors"
        onClick={item.is_directory ? onClick : onClick}
      >
        <div className="flex items-center gap-2 flex-1 min-w-0 pl-0">
          {item.is_directory ? (
            <Folder size={15} className="text-github-secondaryText flex-shrink-0" />
          ) : (
            <FileText size={15} className="text-github-blue flex-shrink-0" />
          )}
          <span className="text-github-text text-sm truncate">{item.name}</span>
        </div>
        <span className="text-github-secondaryText text-sm">{item.is_directory ? "Folder" : "Markdown"}</span>
        <div className="flex items-center gap-3 min-w-0">
          <span className="text-github-secondaryText text-xs truncate">
            {item.modified_str}
          </span>
        </div>
          <button
            onClick={handleMoreClick}
            className="text-github-muted hover:text-github-text transition-colors p-1 rounded opacity-0 group-hover:opacity-100"
            aria-label="More options"
          >
            <MoreHorizontal size={14} />
          </button>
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
