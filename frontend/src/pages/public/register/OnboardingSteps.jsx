import { CheckCircle2 } from 'lucide-react';

const STEPS = [
  { n: 1, title: 'Create your organisation', body: 'Company profile and workspace subdomain.' },
  { n: 2, title: 'Invite your team', body: 'Import staff by CSV or email invite.' },
  { n: 3, title: 'Configure payroll', body: 'Statutory lines, pay cycle and approvals.' },
];

/** What happens after sign-up. */
export default function OnboardingSteps() {
  return (
    <ol className="mt-7 grid gap-3 sm:grid-cols-3">
      {STEPS.map((s) => (
        <li key={s.n} className="rounded-xl border border-line bg-white/70 p-3">
          <p className="flex items-center gap-1.5 text-[12px] font-bold text-brand-deep">
            <CheckCircle2 size={13} className="text-brand" /> Step {s.n}
          </p>
          <p className="mt-1 text-[12px] font-semibold text-ink">{s.title}</p>
          <p className="text-[11.5px] leading-snug text-ink-muted">{s.body}</p>
        </li>
      ))}
    </ol>
  );
}
