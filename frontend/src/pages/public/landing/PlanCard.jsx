import { Link } from 'react-router-dom';
import { CheckCircle2 } from 'lucide-react';
import Button from '../../../components/common/Button';

/** One pricing plan. Prices are display copy; billing is handled server-side. */
export default function PlanCard({ plan: p }) {
  const frame = p.popular ? 'border-brand shadow-pop lg:-mt-3 lg:mb-3' : 'border-[#ECE9F6] hover:shadow-card';
  return (
    <div className={`relative rounded-2xl border bg-white p-6 transition ${frame}`}>
      {p.popular && (
        <span
          className={'absolute -top-3 left-6 rounded-full bg-brand px-2.5 py-1 text-[10.5px] font-bold '
            + 'text-white'}
        >
          Most popular
        </span>
      )}
      <h3 className="text-[15px] font-bold text-ink">{p.name}</h3>
      <p className="mt-1 text-[12.5px] text-ink-muted">{p.blurb}</p>
      <div className="mt-5 flex items-end gap-1.5">
        {p.price ? (
          <>
            <span className="text-[13px] font-semibold text-ink-muted">KES</span>
            <span className="text-[32px] font-extrabold leading-none text-ink">{p.price}</span>
          </>
        ) : (
          <span className="text-[26px] font-extrabold leading-none text-ink">Let’s talk</span>
        )}
      </div>
      <p className="mt-1 text-[11.5px] text-ink-muted">{p.unit}</p>
      <Button
        className="mt-5"
        fullWidth
        variant={p.popular ? 'primary' : 'outline'}
        as={Link}
        to="/register"
      >
        {p.price ? 'Start free trial' : 'Contact sales'}
      </Button>
      <ul className="mt-5 space-y-2.5">
        {p.features.map((f) => (
          <li key={f} className="flex items-start gap-2 text-[12.5px] text-ink">
            <CheckCircle2 size={14} className="mt-0.5 shrink-0 text-success" /> {f}
          </li>
        ))}
      </ul>
    </div>
  );
}
