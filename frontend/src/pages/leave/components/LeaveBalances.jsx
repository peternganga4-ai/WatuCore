import { Info } from 'lucide-react';
import Card from '../../../components/common/Card';

/** Remaining days per leave type, as calculated by the backend. */
export default function LeaveBalances({ balances }) {
  return (
    <Card
      header={{ title: 'My leave balances', subtitle: 'Days remaining this year' }}
      className="lg:col-span-2"
    >
      <div className="grid gap-3 sm:grid-cols-2">
        {balances.map((b) => {
          const left = Math.max(0, b.entitled - b.taken);
          const pct = Math.round((b.taken / b.entitled) * 100);
          return (
            <div key={b.type} className="rounded-xl border border-[#ECE9F6] p-3.5">
              <div className="flex items-baseline justify-between gap-2">
                <p className="text-[12.5px] font-semibold text-ink">{b.type} leave</p>
                <p className="text-[11.5px] text-ink-muted">
                  <span className="text-[15px] font-bold text-ink">{left}</span> / {b.entitled} days left
                </p>
              </div>
              <div className="mt-2.5 h-1.5 overflow-hidden rounded-full bg-[#F1EFF8]">
                <div className="h-full rounded-full" style={{ width: `${pct}%`, background: b.color }} />
              </div>
              <p className="mt-1.5 text-[11px] text-ink-muted">{b.taken} taken · {pct}% used</p>
            </div>
          );
        })}
      </div>
      <p className="mt-3 flex items-start gap-1.5 text-[11.5px] leading-relaxed text-ink-muted">
        <Info size={13} className="mt-0.5 shrink-0" />
        Entitlements follow company policy and Kenyan statutory minimums;
        the backend recalculates them each leave year.
      </p>
    </Card>
  );
}
