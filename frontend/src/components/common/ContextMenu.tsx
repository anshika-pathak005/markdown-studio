import React, { useEffect, useRef } from 'react';

export interface ContextMenuItem {
  label: string;
  icon?: React.ReactNode;
  onClick: () => void;
  danger?: boolean;
  divider?: boolean;
}

interface ContextMenuProps {
  items: ContextMenuItem[];
  position: { x: number; y: number };
  onClose: () => void;
}

export function ContextMenu({ items, position, onClose }: ContextMenuProps) {
  const menuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClick = (e: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        onClose();
      }
    };
    const handleKey = (e: KeyboardEvent) => { if (e.key === 'Escape' && !e.defaultPrevented) { e.preventDefault(); e.stopImmediatePropagation(); onClose(); } };
    document.addEventListener('mousedown', handleClick);
    document.addEventListener('keydown', handleKey);
    return () => {
      document.removeEventListener('mousedown', handleClick);
      document.removeEventListener('keydown', handleKey);
    };
  }, [onClose]);

  // Adjust position to stay in viewport
  const style: React.CSSProperties = {
    position: 'fixed',
    top: Math.min(position.y, window.innerHeight - 200),
    left: Math.min(position.x, window.innerWidth - 200),
    zIndex: 200,
  };

  return (
    <div
      ref={menuRef}
      role="menu"
      style={style}
      className="bg-github-card border border-github-border rounded-lg shadow-2xl py-1 min-w-[160px] fade-in"
    >
      {items.map((item, i) => (
        <React.Fragment key={i}>
          {item.divider && i > 0 && (
            <div className="border-t border-github-border my-1" />
          )}
          <button
            className={`w-full flex items-center gap-2 px-3 py-1.5 text-sm text-left transition-colors
              ${item.danger
                ? 'text-github-dangerText hover:bg-github-selected'
                : 'text-github-text hover:bg-github-secondary'
              }`}
            onClick={() => { item.onClick(); onClose(); }}
          >
            {item.icon && <span className="w-4 flex-shrink-0">{item.icon}</span>}
            {item.label}
          </button>
        </React.Fragment>
      ))}
    </div>
  );
}
