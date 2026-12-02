import { useState } from 'react';
import { HelpCircle, ChevronDown, Mail, BookOpen } from 'lucide-react';
import { Link } from 'react-router-dom';
import PageHeader from '../../components/layout/PageHeader';
import Card from '../../components/common/Card';
import { useTenant } from '../../context/TenantContext';

const topics = [
  ['How do I request time off?', 'Open Leave Management, choose Request leave, select the leave type and dates, then submit it for your manager to review.'],
  ['Where can I find my payslip?', 'Open Payroll to view available payslips and payroll information for your account.'],
  ['How do I update my employee details?', 'Open My Profile to review your details. Contact your HR administrator if a field needs to be changed.'],
  ['Who can help with access or account issues?', 'Contact your organisation’s HR or system administrator for help with access, permissions or account changes.'],
];

export default function HelpPage() {
  const [open, setOpen] = useState(0);
  return (
    <div>
      <PageHeader title="Help & Support" description="Quick answers and ways to get help using your HR workspace." />
      <div className="grid gap-5 lg:grid-cols-[1fr_320px]">
        <Card header={{ title: 'Frequently asked questions', subtitle: 'Guidance for common HRMS tasks', action: <HelpCircle size={17} className="text-brand" /> }}>
          <div className="divide-y divide-[#F0EDF8]">{topics.map(([question, answer], index) => <div key={question} className="py-3 first:pt-0 last:pb-0"><button type="button" className="flex w-full items-center justify-between gap-3 text-left text-[13px] font-semibold text-ink" aria-expanded={open === index} onClick={() => setOpen(open === index ? -1 : index)}>{question}<ChevronDown size={15} className={`shrink-0 text-ink-muted transition ${open === index ? 'rotate-180' : ''}`} /></button>{open === index && <p className="mt-2 pr-6 text-[12.5px] leading-relaxed text-ink-muted">{answer}</p>}</div>)}</div>
        </Card>
        <div className="space-y-4">
          <HrContactCard />
          <Card header={{ title: 'Quick links', action: <BookOpen size={17} className="text-brand" /> }}><ul className="space-y-2 text-[12.5px] font-medium"><li><Link className="text-brand hover:text-brand-deep" to="/app/leave">Leave management</Link></li><li><Link className="text-brand hover:text-brand-deep" to="/app/payroll">Payroll and payslips</Link></li><li><Link className="text-brand hover:text-brand-deep" to="/app/profile">My profile</Link></li></ul></Card>
        </div>
      </div>
    </div>
  );
}

const LINK_CLASSES =
  'inline-flex items-center gap-2 text-[12.5px] font-semibold text-brand hover:text-brand-deep';

/** Points staff to their organisation's contact address (set in Settings), never a hard-coded one. */
function HrContactCard() {
  const { org } = useTenant();
  const header = {
    title: 'Need more help?',
    subtitle: 'Your HR team can assist with account-specific questions.',
  };
  return (
    <Card header={header}>
      {org?.email ? (
        <a
          href={`mailto:${org.email}`}
          className={LINK_CLASSES}
        >
          <Mail size={15} /> Contact {org.name || 'your organisation'}
        </a>
      ) : (
        <p className="text-[12.5px] text-ink-muted">Contact your HR team or company administrator.</p>
      )}
    </Card>
  );
}
