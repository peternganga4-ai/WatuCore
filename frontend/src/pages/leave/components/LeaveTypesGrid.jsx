import Badge from '../../../components/common/Badge';

const Term = ({ label, children }) => (
  <div className="flex justify-between">
    <dt className="text-ink-muted">{label}</dt>
    <dd className="font-medium text-ink">{children}</dd>
  </div>
);

/** The organisation's leave types and their policy settings. */
export default function LeaveTypesGrid({ types }) {
  return (
    <div className="p-4">
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
        {types.map((t) => (
          <div key={t.id} className="rounded-xl border border-[#ECE9F6] p-4">
            <div className="flex items-center justify-between gap-2">
              <p className="flex items-center gap-2 text-[13px] font-semibold text-ink">
                <span className="h-2.5 w-2.5 rounded-full" style={{ background: t.color }} />
                {t.name}
              </p>
              <Badge tone={t.paid ? 'success' : 'neutral'}>{t.paid ? 'Paid' : 'Unpaid'}</Badge>
            </div>
            <dl className="mt-3 space-y-1.5 text-[12px]">
              <Term label="Entitlement">{t.entitlement} days</Term>
              <Term label="Carry over">{t.carryOver ? 'Allowed' : 'Not allowed'}</Term>
              <Term label="Notice period">{t.noticeDays ? `${t.noticeDays} days` : 'None'}</Term>
            </dl>
          </div>
        ))}
      </div>
    </div>
  );
}
