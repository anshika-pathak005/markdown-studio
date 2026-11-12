import { ChevronRight, ArrowLeft } from 'lucide-react';
import type { BreadcrumbItem } from '../../types';

interface BreadcrumbProps {
  items: BreadcrumbItem[];
  onNavigate: (path: string) => void;
  onBack?: () => void;
}

export function Breadcrumb({ items, onNavigate, onBack }: BreadcrumbProps) {
  return (
    <div className="flex items-center gap-1.5 text-xs text-github-secondaryText min-w-0">
      {onBack && (
        <button
          onClick={onBack}
          className="p-1.5 -ml-1 text-github-secondaryText hover:text-github-text hover:bg-github-secondary rounded-md border border-transparent hover:border-github-border transition-colors flex items-center justify-center cursor-pointer mr-1"
          title="Go back"
          aria-label="Go back"
        >
          <ArrowLeft size={14} />
        </button>
      )}
      {items.map((item, i) => (
        <span key={item.path} className="flex items-center gap-1.5 min-w-0">
          {i > 0 && <ChevronRight size={13} className="flex-shrink-0 text-github-muted" />}
          {i < items.length - 1 ? (
            <button
              onClick={() => onNavigate(item.path)}
              className="hover:text-github-text hover:underline transition-colors truncate max-w-[140px] font-medium cursor-pointer"
            >
              {item.name}
            </button>
          ) : (
            <span className="text-github-text font-semibold truncate max-w-[200px]">{item.name}</span>
          )}
        </span>
      ))}
    </div>
  );
}
