import { CheckCircle2 } from 'lucide-react';
import PreviewSidebar from './PreviewSidebar';

// Static sample figures for the hero illustration only.
const PREVIEW_STATS = [
  ['Total employees', '22', '+4.8%'], ['Attendance rate', '95.2%', '+1.1%'],
  ['Pending leave', '5', '−2'], ['Monthly payroll', 'KES 5.1M', '+2.4%'],
];
const PREVIEW_MONTHS = ['Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov'];
const PILL = 'rounded-md bg-white px-2 py-1 text-[10px] text-ink-muted border border-[#ECE9F6]';

/** The illustrated dashboard in the landing hero (decorative, not live data). */
export default function ProductPreview() {
  return (
    <div className="relative animate-fade-in">
      <div className="absolute -inset-4 -z-10 rounded-[28px] bg-brand/10 blur-2xl" aria-hidden="true" />
      <div className="overflow-hidden rounded-2xl border border-[#ECE9F6] bg-white shadow-pop">
        <div className="flex items-center gap-1.5 border-b border-[#F0EDF8] bg-[#FBFAFE] px-4 py-2.5">
          <span className="h-2.5 w-2.5 rounded-full bg-[#E6E2F3]" />
          <span className="h-2.5 w-2.5 rounded-full bg-[#E6E2F3]" />
          <span className="h-2.5 w-2.5 rounded-full bg-[#E6E2F3]" />
          <span className={`ml-3 ${PILL}`}>Watucore · Dashboard</span>
        </div>
        <div className="flex">
          <PreviewSidebar />
          <div className="flex-1 bg-surface p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-[10px] text-ink-muted">Karibu, Amina</p>
                <p className="text-[13px] font-bold text-ink">HR Dashboard</p>
              </div>
              <span
                className={'rounded-full bg-white px-2 py-1 text-[8.5px] font-semibold text-ink-muted border '
                  + 'border-[#ECE9F6]'}
              >
                Nov 2026
              </span>
            </div>
            <div className="mt-3 grid grid-cols-2 gap-2">
              {PREVIEW_STATS.map(([label, val, delta]) => (
                <div key={label} className="rounded-lg bg-white p-2.5 border border-[#ECE9F6]">
                  <p className="text-[8px] text-ink-muted">{label}</p>
                  <p className="text-[13px] font-bold text-ink mt-0.5">{val}</p>
                  <p className="text-[8px] font-semibold text-success">{delta}</p>
                </div>
              ))}
            </div>
            <div className="mt-2 rounded-lg bg-white p-3 border border-[#ECE9F6]">
              <p className="text-[8.5px] font-semibold text-ink">Attendance trend</p>
              <svg viewBox="0 0 240 54" className="mt-1.5 w-full" aria-hidden="true">
                <defs>
                  <linearGradient id="hero-grad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#5B2BEF" stopOpacity=".28" />
                    <stop offset="100%" stopColor="#5B2BEF" stopOpacity="0" />
                  </linearGradient>
                </defs>
                <path
                  d="M0,40 L40,34 L80,36 L120,24 L160,20 L200,14 L240,18 L240,54 L0,54 Z"
                  fill="url(#hero-grad)"
                />
                <path d="M0,40 L40,34 L80,36 L120,24 L160,20 L200,14 L240,18" fill="none" stroke="#5B2BEF"
                  strokeWidth="2" />
              </svg>
              <div className="mt-1 flex justify-between text-[7px] text-ink-muted">
                {PREVIEW_MONTHS.map((m) => <span key={m}>{m}</span>)}
              </div>
            </div>
          </div>
        </div>
      </div>
      <div
        className={'absolute -bottom-5 -left-3 hidden sm:flex items-center gap-2 rounded-xl border '
          + 'border-[#ECE9F6] bg-white px-3 py-2 shadow-pop'}
      >
        <span className="grid h-7 w-7 place-items-center rounded-lg bg-success/10 text-success">
          <CheckCircle2 size={14} />
        </span>
        <span>
          <span className="block text-[10.5px] font-semibold text-ink">Payroll approved</span>
          <span className="block text-[9px] text-ink-muted">22 employees · KES 5.1M</span>
        </span>
      </div>
    </div>
  );
}
