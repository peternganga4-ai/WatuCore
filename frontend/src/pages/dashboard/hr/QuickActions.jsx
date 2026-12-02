import { useNavigate } from 'react-router-dom';
import { UserPlus, CalendarCheck, CalendarOff, Wallet, ChevronRight } from 'lucide-react';

const ACTIONS = [
  { label: 'Add employee', description: 'Onboard a new hire', icon: UserPlus, to: '/app/employees/new',
    tone: 'bg-brand text-white' },
  { label: 'Record attendance', description: 'Manual clock-in', icon: CalendarCheck,
    to: '/app/attendance?action=manual', tone: 'bg-brand-pale text-brand-deep' },
  { label: 'Manage leave', description: 'Review pending requests', icon: CalendarOff, to: '/app/leave',
    tone: 'bg-warning/10 text-[#B45309]' },
  { label: 'Process payroll', description: 'Current payroll cycle', icon: Wallet, to: '/app/payroll',
    tone: 'bg-success/10 text-success' },
];

// Shortcut visibility per role (usability only: each target page and API checks again).
const visibleFor = (role) => (a) => {
  if (a.label === 'Add employee') return ['company_admin', 'hr_manager'].includes(role);
  if (a.label === 'Record attendance') return ['company_admin', 'hr_manager', 'dept_manager'].includes(role);
  if (a.label === 'Process payroll') {
    return ['company_admin', 'hr_manager', 'payroll_officer'].includes(role);
  }
  return true;
};

const ROW = 'group flex items-center gap-3 rounded-xl border border-[#ECE9F6] px-3 py-2.5 text-left '
  + 'transition hover:border-brand/40 hover:bg-[#FBFAFE]';
const CHEVRON = 'shrink-0 text-[#C7C2DC] transition group-hover:translate-x-0.5 group-hover:text-brand';

/** The four most common HR shortcuts. */
export default function QuickActions({ role }) {
  const navigate = useNavigate();
  return (
    <div className="mt-5 grid gap-5 lg:grid-cols-3">
      <section className="card p-5">
        <h3 className="text-[15px] font-semibold text-ink">Quick actions</h3>
        <p className="mt-1 text-[12.5px] text-ink-muted">The four things HR does most often.</p>
        <div className="mt-4 grid gap-2">
          {ACTIONS.filter(visibleFor(role)).map((a) => (
            <button key={a.label} onClick={() => navigate(a.to)} className={ROW}>
              <span className={`grid h-9 w-9 shrink-0 place-items-center rounded-lg ${a.tone}`}>
                <a.icon size={16} />
              </span>
              <span className="min-w-0 flex-1">
                <span className="block text-[13px] font-semibold text-ink">{a.label}</span>
                <span className="block text-[11.5px] text-ink-muted">{a.description}</span>
              </span>
              <ChevronRight size={15} className={CHEVRON} />
            </button>
          ))}
        </div>
      </section>
    </div>
  );
}
