import { ArrowRight } from 'lucide-react';
import { benefits, beforeAfter } from './productContent';

/** Benefits list and the illustrative month-end before/after comparison. */
export default function BenefitsSection() {
  return (
    <section id="benefits" className="scroll-mt-24 bg-white border-t border-[#ECE9F6]">
      <div className="mx-auto max-w-7xl px-5 sm:px-8 py-20 grid gap-12 lg:grid-cols-2 lg:items-center">
        <div>
          <p className="text-[11.5px] font-bold uppercase tracking-[0.16em] text-brand">Benefits</p>
          <h2 className="mt-3 text-[28px] sm:text-[34px] font-bold tracking-tight text-ink leading-tight">
            Built around the way HR work actually happens
          </h2>
          <div className="mt-8 space-y-6">
            {benefits.map((b, i) => (
              <div key={b.title} className="flex gap-4">
                <span
                  className={'grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-brand-deep text-[12px] '
                    + 'font-bold text-white'}
                >{i + 1}</span>
                <div>
                  <h3 className="text-[14.5px] font-semibold text-ink">{b.title}</h3>
                  <p className="mt-1 text-[13px] leading-relaxed text-ink-muted">{b.body}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
        <div className="rounded-2xl border border-[#ECE9F6] bg-surface p-6 sm:p-8">
          <p
            className={'text-[11.5px] font-bold uppercase tracking-[0.16em] text-ink-muted'}
          >Month-end, before and after</p>
          <div className="mt-5 space-y-4">
            {beforeAfter.map(([task, before, after]) => (
              <div key={task} className="rounded-xl bg-white p-3.5 border border-[#ECE9F6]">
                <p className="text-[12.5px] font-semibold text-ink">{task}</p>
                <div className="mt-2 flex flex-wrap items-center gap-2 text-[11.5px]">
                  <span className="rounded-md bg-danger/10 px-2 py-1 text-danger line-through">{before}</span>
                  <ArrowRight size={12} className="text-ink-muted" />
                  <span
                    className={'rounded-md bg-success/10 px-2 py-1 font-semibold text-success'}
                  >{after}</span>
                </div>
              </div>
            ))}
          </div>
          <p className="mt-4 text-[11px] leading-snug text-ink-muted">
            Illustrative workflow comparison based on typical manual HR processes — not a measured
            benchmark. Your results depend on headcount and configurations.
          </p>
        </div>
      </div>
    </section>
  );
}
