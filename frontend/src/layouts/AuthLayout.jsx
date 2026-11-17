import { Outlet, Link } from 'react-router-dom';
import { ShieldCheck, Users, Wallet, TrendingUp } from 'lucide-react';
import Logo from '../components/common/Logo';

const points = [
  { icon: Users, title: 'One workforce record', body: 'Employees, documents and org structure kept in sync.' },
  { icon: Wallet, title: 'Payroll that fits Kenya', body: 'PAYE, NSSF, SHA and the Housing Levy in one run.' },
  { icon: TrendingUp, title: 'Decisions with evidence', body: 'Attendance, leave and performance analytics.' },
];

export default function AuthLayout() {
  return (
    <div className="min-h-screen grid lg:grid-cols-2">
      <div className="relative hidden lg:flex flex-col justify-between overflow-hidden bg-brand-deep p-12 text-white">
        <div className="absolute -right-24 -top-24 h-80 w-80 rounded-full bg-brand/30 blur-3xl" aria-hidden="true" />
        <div className="absolute -bottom-32 -left-16 h-96 w-96 rounded-full bg-brand-light/15 blur-3xl" aria-hidden="true" />

        <div className="relative">
          <Logo inverted />
        </div>

        <div className="relative max-w-md">
          <p className="inline-flex items-center gap-2 rounded-full border border-white/20 px-3 py-1.5 text-[11.5px] font-medium text-white/70">
            <ShieldCheck size={13} /> Built for Kenyan organisations
          </p>
          <h2 className="mt-5 text-[30px] font-bold leading-[1.2] tracking-tight">
            The HR platform your people actually enjoy using.
          </h2>
          <p className="mt-3 text-[14px] leading-relaxed text-white/60">
            From onboarding and attendance to payroll and performance — one workspace, one
            source of truth, zero spreadsheets.
          </p>

          <ul className="mt-8 space-y-4">
            {points.map((p) => (
              <li key={p.title} className="flex gap-3">
                <span className="grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-white/10 text-brand-light">
                  <p.icon size={16} />
                </span>
                <div>
                  <p className="text-[13.5px] font-semibold">{p.title}</p>
                  <p className="text-[12.5px] text-white/50 mt-0.5">{p.body}</p>
                </div>
              </li>
            ))}
          </ul>
        </div>

        <p className="relative text-[11.5px] text-white/35">
          © {new Date().getFullYear()} PeopleCore Technologies Ltd · Nairobi, Kenya
        </p>
      </div>

      <div className="flex flex-col">
        <div className="flex items-center justify-between px-5 py-5 sm:px-8 lg:justify-end">
          <div className="lg:hidden"><Logo /></div>
          <Link to="/" className="text-[12.5px] font-medium text-ink-muted hover:text-brand transition">
            ← Back to website
          </Link>
        </div>
        <div className="flex-1 flex items-start sm:items-center justify-center px-5 pb-12 sm:px-8">
          <div className="w-full max-w-[420px]">
            <Outlet />
          </div>
        </div>
      </div>
    </div>
  );
}
