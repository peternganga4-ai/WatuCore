import Badge from '../../../components/common/Badge';

/** Read-only view of the deduction configuration owned by the payroll engine. */
export default function DeductionsTab({ deductions }) {
  return (
    <div className="p-4">
      <div className="divide-y divide-[#F0EDF8]">
        {deductions.map((d) => (
          <div
            key={d.code}
            className="flex flex-col gap-1 py-3.5 sm:flex-row sm:items-center sm:justify-between"
          >
            <div>
              <p className="flex items-center gap-2 text-[13px] font-semibold text-ink">
                {d.label}
                <Badge tone="neutral">{d.code}</Badge>
              </p>
              <p className="text-[11.5px] text-ink-muted">{d.basis}</p>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-[11.5px] text-ink-muted">{d.note}</span>
              <Badge tone={d.enabled ? 'success' : 'neutral'} dot>{d.enabled ? 'Enabled' : 'Off'}</Badge>
            </div>
          </div>
        ))}
      </div>
      <p className={'mt-4 rounded-lg bg-[#FBFAFE] px-3 py-2.5 text-[11.5px] leading-relaxed text-ink-muted '
        + 'ring-1 ring-inset ring-[#ECE9F6]'}>
        Deduction rates are owned by the payroll engine, never by the browser.
        This panel shows configuration only;
        changing rates requires backend authorisation and an audit entry.
      </p>
    </div>
  );
}
