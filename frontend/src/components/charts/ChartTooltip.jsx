export default function ChartTooltip({ active, payload, label, formatter, currencyPrefix }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="rounded-xl border border-[#ECE9F6] bg-white px-3 py-2 shadow-pop">
      {label && <p className="text-[11.5px] font-bold text-ink-muted mb-1.5 uppercase tracking-wide">{label}</p>}
      {payload.map((p) => (
        <div key={p.dataKey || p.name} className="flex items-center gap-2 text-[12.5px]">
          <span className="h-2 w-2 rounded-full" style={{ background: p.color || p.fill }} />
          <span className="text-ink-muted">{p.name}</span>
          <span className="ml-auto font-semibold text-ink">
            {formatter ? formatter(p.value) : currencyPrefix ? `${currencyPrefix} ${Number(p.value).toLocaleString()}` : p.value}
          </span>
        </div>
      ))}
    </div>
  );
}
