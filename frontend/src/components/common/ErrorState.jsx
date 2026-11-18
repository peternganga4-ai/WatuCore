import { AlertTriangle, RotateCcw } from 'lucide-react';
import Button from './Button';

export default function ErrorState({
  title = 'Something went wrong',
  description = 'We could not load this section. Please try again.',
  onRetry,
}) {
  return (
    <div className="flex flex-col items-center justify-center text-center px-6 py-14">
      <div className="h-14 w-14 rounded-2xl bg-danger/10 grid place-items-center text-danger mb-4">
        <AlertTriangle size={24} />
      </div>
      <h4 className="text-[15px] font-semibold text-ink">{title}</h4>
      <p className="text-[13px] text-ink-muted mt-1.5 max-w-sm">{description}</p>
      {onRetry && (
        <Button variant="outline" size="sm" icon={RotateCcw} className="mt-4" onClick={onRetry}>
          Try again
        </Button>
      )}
    </div>
  );
}
