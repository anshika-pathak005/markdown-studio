import { ChevronRight, ArrowLeft } from 'lucide-react';
import type { BreadcrumbItem } from '../../types';

interface BreadcrumbProps {
  items: BreadcrumbItem[];
  onNavigate: (path: string) => void;
  onBack?: () => void;
}

export function Breadcrumb({ items, onNavigate, onBack }: BreadcrumbProps) {
  return (
    <div className="flex items-center gap-2 text-sm text-github-secondaryText min-w-0 select-none">
      {onBack && (
        <button
          onClick={onBack}
          className="p-1.5 -ml-1 text-github-secondaryText hover:text-github-text hover:bg-github-secondary rounded-md border border-transparent hover:border-github-border transition-colors flex items-center justify-center cursor-pointer mr-0.5"
          data-tooltip="Go back"
          aria-label="Go back"
        >
          <ArrowLeft size={15} />
        </button>
      )}
      {items.map((item, i) => (
        <span key={item.path} className="flex items-center gap-2 min-w-0">
          {i > 0 && <ChevronRight size={14} className="flex-shrink-0 text-github-muted/80" />}
          {i < items.length - 1 ? (
            <button
              onClick={() => onNavigate(item.path)}
              className="text-sm font-medium text-github-secondaryText hover:text-github-blue hover:underline transition-colors truncate max-w-[200px] cursor-pointer"
            >
              {item.name}
            </button>
          ) : (
            <span className="text-sm font-semibold text-github-text truncate max-w-[280px]">
              {item.name}
            </span>
          )}
        </span>
      ))}
    </div>
  );
}
