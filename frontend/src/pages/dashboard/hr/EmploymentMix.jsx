/** Headcount by employment type, as a share of all employees. */
export default function EmploymentMix({ mix, totalEmployees }) {
  return (
    <div className="mt-5 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
      {mix.map((m) => (
        <div key={m.label} className="card flex items-center gap-3 p-4">
          <span className="h-9 w-1 rounded-full" style={{ background: m.color }} />
          <div>
            <p className="text-[12px] text-ink-muted">{m.label}</p>
            <p className="text-[18px] font-bold leading-tight text-ink">{m.value}</p>
          </div>
          <span className="ml-auto text-[11.5px] font-semibold text-ink-muted">
            {Math.round((m.value / totalEmployees) * 100)}%
          </span>
        </div>
      ))}
    </div>
  );
}
