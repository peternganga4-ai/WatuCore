/** A two-column definition list of [Icon, label, value] rows; blanks show "—". */
export default function DetailList({ rows }) {
  return (
    <dl className="grid gap-x-8 gap-y-5 sm:grid-cols-2">
      {rows.map(([Icon, label, value]) => (
        <div key={label}>
          <dt className="flex items-center gap-1.5 text-[11px] uppercase tracking-wide text-ink-muted">
            <Icon size={12} />
            {label}
          </dt>
          <dd className="mt-1 text-[13px] font-medium text-ink">{value || '—'}</dd>
        </div>
      ))}
    </dl>
  );
}
