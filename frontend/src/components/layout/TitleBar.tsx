import React, { useState } from 'react';
import { Minus, Square, Copy, X } from 'lucide-react';
import { PythonApi } from '../../services/python-api';

interface TitleBarProps {
  title?: string;
  subtitle?: string;
}

export function TitleBar({ title = 'Markdown Studio', subtitle }: TitleBarProps) {
  const [isMaximized, setIsMaximized] = useState(true);

  const handleMinimize = (e: React.MouseEvent) => {
    e.stopPropagation();
    PythonApi.minimizeWindow();
  };

  const handleToggleMaximize = (e?: React.MouseEvent) => {
    if (e) e.stopPropagation();
    setIsMaximized(!isMaximized);
    PythonApi.toggleMaximizeWindow();
  };

  const handleClose = (e: React.MouseEvent) => {
    e.stopPropagation();
    PythonApi.closeWindow();
  };

  const handleMouseDown = (e: React.MouseEvent<HTMLDivElement>) => {
    // Only drag on left click and when not clicking on control buttons
    if (e.button === 0 && !(e.target as HTMLElement).closest('button')) {
      PythonApi.startDrag();
    }
  };

  return (
    <div
      onMouseDown={handleMouseDown}
      onDoubleClick={() => handleToggleMaximize()}
      className="pywebview-drag-region h-10 bg-github-sidebar border-b border-github-border/70 flex items-center justify-between select-none z-50 flex-shrink-0 text-xs text-github-secondaryText"
      style={{ WebkitAppRegion: 'drag' } as React.CSSProperties}
    >
      {/* Left: Brand & Active Document Name */}
      <div className="flex items-center gap-2 pl-3 min-w-0">
        <div className="w-4 h-4 rounded bg-github-card border border-github-border flex items-center justify-center text-github-text font-bold text-[9px] shadow-sm flex-shrink-0">
          M↓
        </div>
        <span className="font-semibold text-github-text text-[12px] tracking-wide flex-shrink-0">
          {title}
        </span>
        {subtitle && (
          <>
            <span className="text-github-muted text-[11px] flex-shrink-0">—</span>
            <span className="text-github-secondaryText text-[11px] truncate max-w-sm">
              {subtitle}
            </span>
          </>
        )}
      </div>

      {/* Center: Draggable spacer */}
      <div className="flex-1 h-full" />

      {/* Right: Window Control Buttons */}
      <div
        className="flex items-center h-full pywebview-no-drag"
        style={{ WebkitAppRegion: 'no-drag' } as React.CSSProperties}
      >
        {/* Minimize */}
        <button
          onClick={handleMinimize}
          data-tooltip="Minimize"
          className="h-full px-3.5 hover:bg-github-secondary text-github-secondaryText hover:text-github-text transition-colors flex items-center justify-center cursor-pointer"
          aria-label="Minimize"
        >
          <Minus size={12} strokeWidth={2} />
        </button>

        {/* Maximize / Restore */}
        <button
          onClick={handleToggleMaximize}
          data-tooltip={isMaximized ? "Restore" : "Maximize"}
          className="h-full px-3.5 hover:bg-github-secondary text-github-secondaryText hover:text-github-text transition-colors flex items-center justify-center cursor-pointer"
          aria-label="Maximize / Restore"
        >
          {isMaximized ? (
            <Copy size={11} strokeWidth={2} className="rotate-90" />
          ) : (
            <Square size={10} strokeWidth={2} />
          )}
        </button>

        {/* Close */}
        <button
          onClick={handleClose}
          data-tooltip="Close"
          className="h-full px-3.5 hover:bg-github-hover text-github-secondaryText hover:text-white transition-colors flex items-center justify-center cursor-pointer"
          aria-label="Close"
        >
          <X size={13} strokeWidth={2} />
        </button>
      </div>
    </div>
  );
}
