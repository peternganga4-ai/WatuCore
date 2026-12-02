import { ShieldCheck } from 'lucide-react';
import { security } from './trustContent';

/** Security commitments, with the certification-status caveat. */
export default function SecuritySection() {
  return (
    <section id="security" className="scroll-mt-24 bg-brand-deep text-white">
      <div className="mx-auto max-w-7xl px-5 sm:px-8 py-20">
        <div className="max-w-2xl">
          <p className="text-[11.5px] font-bold uppercase tracking-[0.16em] text-brand-light">Security</p>
          <h2 className="mt-3 text-[28px] sm:text-[34px] font-bold tracking-tight leading-tight">
            People data is sensitive. We treat it that way.
          </h2>
          <p className="mt-3 text-[14.5px] leading-relaxed text-white/60">
            Salaries, medical information and identity documents demand more than a login form.
            Access is scoped, changes are logged, and tenants are isolated by design.
          </p>
        </div>
        <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {security.map((s) => (
            <div key={s.title} className="rounded-2xl border border-white/10 bg-white/[0.05] p-5">
              <div className="grid h-9 w-9 place-items-center rounded-lg bg-brand-light/20 text-brand-light">
                <s.icon size={16} />
              </div>
              <h3 className="mt-3.5 text-[13.5px] font-semibold">{s.title}</h3>
              <p className="mt-1.5 text-[12.5px] leading-relaxed text-white/55">{s.body}</p>
            </div>
          ))}
        </div>
        {/* Keep this caveat until certification is actually granted. */}
        <p className="mt-8 flex items-start gap-2 text-[11.5px] leading-snug text-white/40">
          <ShieldCheck size={13} className="mt-0.5 shrink-0" />
          Certification status: controls described here are product design commitments. Formal ISO 27001
          certification and Data Processor registration are pending — ask our team for the current status
          before relying on them in procurement.
        </p>
      </div>
    </section>
  );
}
