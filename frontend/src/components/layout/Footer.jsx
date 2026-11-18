import { Link } from 'react-router-dom';
import Logo from '../common/Logo';

const columns = [
  { title: 'Product', links: [['Features', '/#features'], ['Modules', '/#modules'], ['Security', '/#security'], ['Pricing', '/#pricing']] },
  { title: 'Company', links: [['About us', '/#benefits'], ['Testimonials', '/#testimonials'], ['Contact sales', '/register'], ['Request a demo', '/register']] },
  { title: 'Resources', links: [['Help centre', '/app/help'], ['System status', '/app/help'], ['Privacy policy', '/app/help'], ['Data protection', '/app/help']] },
];

export default function Footer({ variant = 'full' }) {
  if (variant === 'minimal') {
    return (
      <footer className="px-6 py-6 text-center text-[11.5px] text-ink-muted border-t border-[#ECE9F6] mt-auto">
        © {new Date().getFullYear()} PeopleCore HRMS · Workspace module shells ready for Flask API integration
      </footer>
    );
  }

  return (
    <footer className="bg-brand-deep text-white/70 mt-auto">
      <div className="mx-auto max-w-7xl px-6 py-14 grid gap-10 md:grid-cols-2 lg:grid-cols-5">
        <div className="lg:col-span-2">
          <Logo inverted />
          <p className="mt-4 max-w-sm text-[13.5px] leading-relaxed text-white/55">
            Workforce management for Kenyan and African organisations — employees, attendance, leave,
            payroll, recruitment and performance in one secure platform.
          </p>
          <p className="mt-5 inline-flex items-center gap-2 rounded-full border border-white/15 px-3 py-1.5 text-[11.5px] text-white/60">
            Nairobi, Kenya · EAT (UTC+3)
          </p>
        </div>
        {columns.map((col) => (
          <div key={col.title}>
            <h4 className="text-[12px] font-bold uppercase tracking-wider text-white">{col.title}</h4>
            <ul className="mt-4 space-y-2.5">
              {col.links.map(([label, to]) => (
                <li key={label}>
                  <Link to={to} className="text-[13px] text-white/55 hover:text-white transition">{label}</Link>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
      <div className="border-t border-white/10">
        <div className="mx-auto flex max-w-7xl flex-col gap-3 px-6 py-5 text-[11.5px] text-white/40 sm:flex-row sm:items-center sm:justify-between">
          <p>© {new Date().getFullYear()} PeopleCore Technologies Ltd. All rights reserved.</p>
          <p className="flex flex-wrap gap-4">
            <span>Terms</span><span>Privacy</span><span>Data Processing Agreement</span>
          </p>
        </div>
      </div>
    </footer>
  );
}
