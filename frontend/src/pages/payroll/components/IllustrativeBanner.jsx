import { AlertTriangle } from 'lucide-react';

/** Shown when the backend marks the register as illustrative (demo statutory tables). */
export default function IllustrativeBanner() {
  return (
    <div
      className={'mb-5 flex items-start gap-2.5 rounded-xl border border-warning/30 '
        + 'bg-warning/[0.07] px-4 py-3'}
    >
      <AlertTriangle size={16} className="mt-0.5 shrink-0 text-[#B45309]" />
      <div>
        <p className="text-[12.5px] font-semibold text-[#8A5A05]">
          Illustrative figures — not a payroll calculator
        </p>
        <p className="mt-0.5 text-[11.5px] leading-relaxed text-[#8A5A05]/85">
          This payroll was calculated with demo statutory tables, so it cannot be approved or paid.
          Load verified PAYE, NSSF, SHA and AHL tables, then recalculate the run.
        </p>
      </div>
    </div>
  );
}
