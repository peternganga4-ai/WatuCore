import { CheckCircle2, AlertTriangle, Info, XCircle, X } from 'lucide-react';
import { useUI } from '../../context/UIContext';

const TONES = {
  success: { icon: CheckCircle2, ring: 'text-success', bar: 'bg-success' },
  error: { icon: XCircle, ring: 'text-danger', bar: 'bg-danger' },
  warning: { icon: AlertTriangle, ring: 'text-warning', bar: 'bg-warning' },
  info: { icon: Info, ring: 'text-brand', bar: 'bg-brand' },
};

/** Single global mount point for toast notifications. */
export default function ToastHost() {
  const { toasts, dismiss } = useUI();
  if (!toasts.length) return null;

  return (
    <div
      className="pointer-events-none fixed bottom-4 right-4 z-[70] flex w-[min(92vw,360px)] flex-col gap-2"
      role="status"
      aria-live="polite"
    >
      {toasts.map((t) => {
        const tone = TONES[t.type] || TONES.info;
        const Icon = tone.icon;
        return (
          <div
            key={t.id}
            className="pointer-events-auto flex items-start gap-3 overflow-hidden rounded-xl border border-line bg-white p-3.5 shadow-pop"
          >
            <span className={`mt-0.5 shrink-0 ${tone.ring}`}>
              <Icon size={17} />
            </span>
            <div className="min-w-0 flex-1">
              {t.title ? <p className="text-[13px] font-semibold text-ink">{t.title}</p> : null}
              <p className="text-[12.5px] leading-snug text-ink-muted">{t.message}</p>
            </div>
            <button
              type="button"
              onClick={() => dismiss(t.id)}
              className="rounded-md p-1 text-ink-muted transition hover:bg-surface hover:text-ink"
              aria-label="Dismiss notification"
            >
              <X size={14} />
            </button>
          </div>
        );
      })}
    </div>
  );
}
