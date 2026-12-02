import Badge from '../../../components/common/Badge';
import { modules } from './productContent';

/** The module catalogue. */
export default function ModulesSection() {
  return (
    <section id="modules" className="scroll-mt-24 bg-surface border-t border-[#ECE9F6]">
      <div className="mx-auto max-w-7xl px-5 sm:px-8 py-20">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div className="max-w-2xl">
            <p className="text-[11.5px] font-bold uppercase tracking-[0.16em] text-brand">Modules</p>
            <h2 className="mt-3 text-[28px] sm:text-[34px] font-bold tracking-tight text-ink leading-tight">
              Ten modules. One platform.
            </h2>
            <p className="mt-3 text-[14.5px] text-ink-muted">
              Switch modules on as you grow — no migrations, no duplicate records, no second login.
            </p>
          </div>
          <Badge tone="brand" dot>All modules included in Growth</Badge>
        </div>
        <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {modules.map((m) => (
            <div key={m.name}
              className={'group rounded-2xl border border-[#ECE9F6] bg-white p-5 transition '
                + 'hover:-translate-y-0.5 hover:shadow-card'}
            >
              <div
                className={'grid h-10 w-10 place-items-center rounded-xl bg-brand-pale text-brand transition '
                  + 'group-hover:bg-brand group-hover:text-white'}
              >
                <m.icon size={18} />
              </div>
              <h3 className="mt-3.5 text-[14px] font-semibold text-ink">{m.name}</h3>
              <p className="mt-1.5 text-[12.5px] leading-relaxed text-ink-muted">{m.body}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
