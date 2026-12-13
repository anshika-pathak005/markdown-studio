import { CheckCircle, XCircle, Info, X } from 'lucide-react';
import type { Toast } from '../../hooks/useApp';

interface ToastContainerProps {
  toasts: Toast[];
  onDismiss: (id: string) => void;
}

export function ToastContainer({ toasts, onDismiss }: ToastContainerProps) {
  if (toasts.length === 0) return null;

  return (
    <div className="fixed bottom-5 right-5 z-[100] flex flex-col gap-2 pointer-events-none">
      {toasts.map((toast) => (
        <ToastItem key={toast.id} toast={toast} onDismiss={onDismiss} />
      ))}
    </div>
  );
}

function ToastItem({ toast, onDismiss }: { toast: Toast; onDismiss: (id: string) => void }) {
  const icons = {
    success: <CheckCircle size={15} className="text-github-successText flex-shrink-0" />,
    error: <XCircle size={15} className="text-github-dangerText flex-shrink-0" />,
    info: <Info size={15} className="text-github-blue flex-shrink-0" />,
  };

  return (
    <div className="pointer-events-auto flex items-center gap-3 bg-github-card border border-github-border rounded-lg px-4 py-3 shadow-xl min-w-[260px] max-w-sm fade-in">
      {icons[toast.type]}
      <span className="text-github-text text-sm flex-1">{toast.message}</span>
      <button
        onClick={() => onDismiss(toast.id)}
        className="text-github-muted hover:text-github-text transition-colors"
        aria-label="Dismiss"
      >
        <X size={13} />
      </button>
    </div>
  );
}
