const PREVIEW_NAV = ['Dashboard', 'Employees', 'Attendance', 'Leave', 'Payroll', 'Reports'];
const NAV_ACTIVE = 'bg-white font-semibold text-brand-deep';

/** The mock sidebar inside the landing hero's product preview. */
export default function PreviewSidebar() {
  return (
    <div className="hidden w-[122px] shrink-0 bg-brand-deep p-3 sm:block">
      <div className="flex items-center gap-1.5 text-white">
        <img src="/brand/watucore-icon.svg" alt="" className="h-5 w-5 rounded" />
        <span className="text-[10px] font-bold">Watucore</span>
      </div>
      <div className="mt-4 space-y-1">
        {PREVIEW_NAV.map((n, i) => (
          <div
            key={n}
            className={`rounded px-2 py-1.5 text-[9px] ${i === 0 ? NAV_ACTIVE : 'text-white/55'}`}
          >
            {n}
          </div>
        ))}
      </div>
    </div>
  );
}
