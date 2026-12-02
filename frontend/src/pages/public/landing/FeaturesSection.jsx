import { CheckCircle2 } from 'lucide-react';
import { features } from './productContent';

/** "Everything your HR team does" feature grid. */
export default function FeaturesSection() {
  return (
    <section id="features" className="scroll-mt-24 border-t border-[#ECE9F6] bg-white">
      <div className="mx-auto max-w-7xl px-5 sm:px-8 py-20">
        <div className="max-w-2xl">
          <p className="text-[11.5px] font-bold uppercase tracking-[0.16em] text-brand">Features</p>
          <h2 className="mt-3 text-[28px] sm:text-[34px] font-bold tracking-tight text-ink leading-tight">
            Everything your HR team does, without the spreadsheets
          </h2>
          <p className="mt-3 text-[14.5px] text-ink-muted">
            Replace the ten tools and trackers you are patching together today with one workspace
            that shares a single employee record across every module.
          </p>
        </div>
        <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {features.map(([title, body]) => (
            <div key={title}
              className={'rounded-2xl border border-[#ECE9F6] bg-surface p-5 transition '
                + 'hover:border-brand-light/60 hover:shadow-card'}
            >
              <div
                className={'grid h-9 w-9 place-items-center rounded-lg bg-brand text-white'}
              ><CheckCircle2 size={16} /></div>
              <h3 className="mt-3.5 text-[14.5px] font-semibold text-ink">{title}</h3>
              <p className="mt-1.5 text-[13px] leading-relaxed text-ink-muted">{body}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
