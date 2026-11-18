import { CheckCircle2, AlertTriangle, Info, XCircle, X } from 'lucide-react';
import { useUI } from '../../context/UIContext';
import cn from '../../utils/cn';

const config = {
  success: { icon: CheckCircle2, ring: 'text-success bg-success/10' },
  error: { icon: XCircle, ring: 'text-danger bg-danger/10' },
  warning: { icon: AlertTriangle, ring: 'text-warning bg-warning/10' },
  info: { icon: Info, ring: 'text-info bg-info/10' },
};

export default function ToastHost() {
  const { toasts, dismiss } = useUI();
  if (!toasts.length) return null;
  return (
    <div className="fixed bottom-4 right-4 z-[120] flex w-[calc(100vw-2rem)] max-w-sm flex-col gap-2" aria-live="polite">
      {toasts.map((t) => {
        const { icon: Icon, ring } = config[t.type] || config.info;
        return (
          <div
            key={t.id}
            className="flex items-start gap-3 rounded-xl border border-[#ECE9F6] bg-white p-3.5 shadow-pop animate-fade-in"
          >
            <span className={cn('mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-lg', ring)}>
              <Icon size={16} />
            </span>
            <div className="min-w-0 flex-1">
              <p className="text-[13px] font-semibold text-ink">{t.title}</p>
              <p className="mt-0.5 text-[12.5px] leading-snug text-ink-muted">{t.message}</p>
            </div>
            <button onClick={() => dismiss(t.id)} className="text-[#A5A2BC] hover:text-ink transition" aria-label="Dismiss">
              <X size={14} />
            </button>
          </div>
        );
      })}
    </div>
  );
}
