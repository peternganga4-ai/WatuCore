import { Check } from 'lucide-react';
import cn from '../../../utils/cn';
import { steps } from './steps';

/** The sticky stepper; completed steps can be revisited, later ones cannot be skipped to. */
export default function StepNav({ step, setStep }) {
  return (
    <aside className="card h-fit p-4 lg:sticky lg:top-24">
      <ol className="space-y-1">
        {steps.map((s, i) => {
          const done = i < step;
          const current = i === step;
          return (
            <li key={s.id}>
              <button
                type="button"
                onClick={() => i < step && setStep(i)}
                className={cn(
                  'flex w-full items-start gap-3 rounded-xl px-3 py-2.5 text-left transition',
                  current && 'bg-brand-pale',
                  i < step && 'hover:bg-[#FBFAFE]'
                )}
              >
                <span
                  className={cn(
                    'mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-full text-[11px] font-bold',
                    done && 'bg-success text-white',
                    current && 'bg-brand text-white',
                    !done && !current && 'bg-[#F1EFF8] text-ink-muted'
                  )}
                >
                  {done ? <Check size={13} strokeWidth={3} /> : s.id}
                </span>
                <span className="min-w-0">
                  <span
                    className={cn(
                      'block text-[12.5px] font-semibold',
                      current ? 'text-brand-deep' : 'text-ink',
                    )}
                  >
                    {s.title}
                  </span>
                  <span className="block text-[11px] leading-snug text-ink-muted">{s.hint}</span>
                </span>
              </button>
            </li>
          );
        })}
      </ol>
      <div className="mt-3 border-t border-[#F0EDF8] pt-3">
        <div className="h-1.5 overflow-hidden rounded-full bg-[#F1EFF8]">
          <div
            className="h-full rounded-full bg-brand transition-all duration-300"
            style={{ width: `${((step + 1) / steps.length) * 100}%` }}
          />
        </div>
        <p className="mt-2 text-[11px] text-ink-muted">Step {step + 1} of {steps.length}</p>
      </div>
    </aside>
  );
}
