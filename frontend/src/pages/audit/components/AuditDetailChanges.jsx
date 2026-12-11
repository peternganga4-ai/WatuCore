const HEAD = 'px-3 py-2 text-left text-[11px] font-semibold uppercase tracking-wide text-ink-muted';
const CELL = 'px-3 py-2 align-top text-[13px]';

/** One field; changed rows are marked in words and bold, not by colour alone. */
function ChangeRow({ row, isNew }) {
  const weight = row.changed ? 'font-semibold text-ink' : 'text-ink-muted';
  return (
    <tr className="border-t border-[#F0EDF8]">
      <th scope="row" className={`${CELL} text-left font-medium text-ink`}>
        {row.label}
        {row.changed && (
          <span className="ml-2 rounded bg-brand-pale px-1.5 py-0.5 text-[10.5px] font-semibold
            uppercase tracking-wide text-brand-deep">Changed</span>
        )}
      </th>
      {!isNew && <td className={`${CELL} ${weight}`}>{row.before}</td>}
      <td className={`${CELL} ${isNew ? 'text-ink' : weight}`}>{row.after}</td>
    </tr>
  );
}

/**
 * The before/after day from auditDetailView. Every value is plain text from that
 * helper, rendered by React as text; no HTML is ever injected.
 */
export default function AuditDetailChanges({ view }) {
  const { isNew, rows, reason, changedCount } = view;
  return (
    <section aria-labelledby="audit-changes-heading">
      <h4 id="audit-changes-heading" className="text-[13.5px] font-semibold text-ink">
        {isNew ? 'Recorded day' : 'Changes'}
      </h4>
      <p className="mt-1 text-[12.5px] text-ink-muted">
        {isNew
          ? 'This was a new record: there was no earlier record for this day.'
          : `${changedCount} of ${rows.length} fields changed.`}
      </p>
      <div className="mt-3 overflow-x-auto rounded-xl border border-[#F0EDF8]">
        <table className="min-w-full">
          <thead className="bg-[#FBFAFE]">
            <tr>
              <th scope="col" className={HEAD}>Field</th>
              {!isNew && <th scope="col" className={HEAD}>Before</th>}
              <th scope="col" className={HEAD}>{isNew ? 'Recorded' : 'After'}</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => <ChangeRow key={row.key} row={row} isNew={isNew} />)}
          </tbody>
        </table>
      </div>
      {reason && (
        <div className="mt-3">
          <p className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">Reason</p>
          <p className="mt-1 whitespace-pre-wrap break-words text-[13px] text-ink">{reason}</p>
        </div>
      )}
    </section>
  );
}
