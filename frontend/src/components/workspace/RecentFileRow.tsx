import { FileText, ChevronRight } from 'lucide-react';
import { RecentFile } from '../../types';

interface RecentFileRowProps {
  file: RecentFile;
  onClick: () => void;
}

export function RecentFileRow({ file, onClick }: RecentFileRowProps) {
  return (
    <button
      onClick={onClick}
      className="w-full flex items-center gap-3 px-2 py-2.5 text-left hover:bg-github-secondary rounded-md transition-colors group"
    >
      <FileText size={15} className="text-github-blue flex-shrink-0" />
      <span className="flex-1 text-github-text text-sm truncate">{file.name}</span>
      <ChevronRight size={14} className="text-github-muted group-hover:text-github-secondaryText transition-colors flex-shrink-0" />
    </button>
  );
}
