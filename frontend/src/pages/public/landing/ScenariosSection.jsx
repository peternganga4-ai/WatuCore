import { Quote } from 'lucide-react';
import { testimonials } from './trustContent';

/** Illustrative scenarios, clearly labelled as not being customer quotes. */
export default function ScenariosSection() {
  return (
    <section id="testimonials" className="scroll-mt-24 bg-white border-t border-[#ECE9F6]">
      <div className="mx-auto max-w-7xl px-5 sm:px-8 py-20">
        <div className="mx-auto max-w-2xl text-center">
          <p className="text-[11.5px] font-bold uppercase tracking-[0.16em] text-brand">
            Example scenarios
          </p>
          <h2 className="mt-3 text-[28px] sm:text-[34px] font-bold tracking-tight text-ink leading-tight">
            How Watucore fits a typical HR team
          </h2>
        </div>
        <div className="mt-10 grid gap-5 lg:grid-cols-3">
          {testimonials.map((t) => (
            <figure key={t.name} className="flex flex-col rounded-2xl border border-[#ECE9F6] bg-surface p-6">
              <Quote size={20} className="text-brand-light" />
              <blockquote className="mt-3 flex-1 text-[13.5px] leading-relaxed text-ink">
                “{t.quote}”
              </blockquote>
              <div className="mt-5 flex items-center gap-2.5 border-t border-[#ECE9F6] pt-4">
                <span
                  className={'grid h-9 w-9 place-items-center rounded-full bg-brand-deep '
                    + 'text-[11px] font-bold text-white'}
                >
                  {t.initials}
                </span>
                <figcaption>
                  <p className="text-[12.5px] font-semibold text-ink">{t.name}</p>
                  <p className="text-[11.5px] text-ink-muted">{t.role}</p>
                </figcaption>
              </div>
            </figure>
          ))}
        </div>
        <p className="mt-6 text-center text-[11px] text-ink-muted">
          These are illustrative scenarios, not quotes from Watucore customers.
        </p>
      </div>
    </section>
  );
}
