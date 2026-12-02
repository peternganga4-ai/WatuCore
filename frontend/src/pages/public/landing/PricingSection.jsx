import PlanCard from './PlanCard';
import { plans } from './trustContent';

/** Per-employee pricing plans. */
export default function PricingSection() {
  return (
    <section id="pricing" className="scroll-mt-24 bg-surface border-t border-[#ECE9F6]">
      <div className="mx-auto max-w-7xl px-5 sm:px-8 py-20">
        <div className="mx-auto max-w-2xl text-center">
          <p className="text-[11.5px] font-bold uppercase tracking-[0.16em] text-brand">Pricing</p>
          <h2 className="mt-3 text-[28px] sm:text-[34px] font-bold tracking-tight text-ink leading-tight">
            Straightforward pricing per employee
          </h2>
          <p className="mt-3 text-[14.5px] text-ink-muted">
            Billed monthly in Kenyan shillings. Annual billing saves two months. All prices exclude VAT.
          </p>
        </div>
        <div className="mt-10 grid gap-5 lg:grid-cols-3">
          {plans.map((p) => <PlanCard key={p.name} plan={p} />)}
        </div>
      </div>
    </section>
  );
}
