import { Inbox } from 'lucide-react';
import Button from './Button';

export default function EmptyState({ icon: Icon = Inbox, title = 'Nothing here yet', description, actionLabel, onAction, className }) {
  return (
    <div className={`flex flex-col items-center justify-center text-center px-6 py-14 ${className || ''}`}>
      <div className="h-14 w-14 rounded-2xl bg-brand-pale grid place-items-center text-brand mb-4">
        <Icon size={24} strokeWidth={1.8} />
      </div>
      <h4 className="text-[15px] font-semibold text-ink">{title}</h4>
      {description && <p className="text-[13px] text-ink-muted mt-1.5 max-w-sm">{description}</p>}
      {actionLabel && (
        <Button size="sm" className="mt-4" onClick={onAction}>
          {actionLabel}
        </Button>
      )}
    </div>
  );
}
