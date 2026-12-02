import { ChevronUp, ChevronDown } from 'lucide-react';

interface PageScrollerProps {
  onScrollUp: () => void;
  onScrollDown: () => void;
}

export function PageScroller({ onScrollUp, onScrollDown }: PageScrollerProps) {
  return (
    <div
      className="absolute bottom-6 right-7 z-30 flex flex-col gap-1.5 select-none"
      role="navigation"
      aria-label="Page Scroller"
    >
      <button
        onClick={onScrollUp}
        data-tooltip="Scroll Up (70%)"
        aria-label="Scroll Up"
        className="w-8 h-8 rounded-lg bg-github-card/90 hover:bg-github-secondary text-github-secondaryText hover:text-github-text border border-github-border shadow-lg backdrop-blur-sm flex items-center justify-center transition-all hover:scale-105 active:scale-95 cursor-pointer"
      >
        <ChevronUp size={16} strokeWidth={2.2} />
      </button>
      <button
        onClick={onScrollDown}
        data-tooltip="Scroll Down (70%)"
        aria-label="Scroll Down"
        className="w-8 h-8 rounded-lg bg-github-card/90 hover:bg-github-secondary text-github-secondaryText hover:text-github-text border border-github-border shadow-lg backdrop-blur-sm flex items-center justify-center transition-all hover:scale-105 active:scale-95 cursor-pointer"
      >
        <ChevronDown size={16} strokeWidth={2.2} />
      </button>
    </div>
  );
}
