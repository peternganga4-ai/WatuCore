import { Mail, Phone, MapPin, CalendarDays, Building2, Briefcase, Contact } from 'lucide-react';
import Card from '../../../components/common/Card';
import Avatar from '../../../components/common/Avatar';
import Badge, { StatusBadge } from '../../../components/common/Badge';
import { dateShort } from '../../../utils/format';
import { emergencyContact } from './overviewFacts';

/** The sticky identity card: name, status, contact details and emergency contact. */
export default function IdentityCard({ emp }) {
  const contact = emergencyContact(emp.emergency);
  const details = [
    [Contact, 'Employee ID', emp.employeeId],
    [Mail, 'Email', emp.email],
    [Phone, 'Phone', emp.phone],
    [Building2, 'Department', emp.department],
    [Briefcase, 'Reports to', emp.manager || '—'],
    [MapPin, 'Location', emp.location],
    [CalendarDays, 'Joined', dateShort(emp.joiningDate)],
  ];
  return (
    <Card className="h-fit p-5 lg:sticky lg:top-24">
      <div className="flex flex-col items-center text-center">
        <Avatar name={emp.name} size="xl" />
        <h2 className="mt-3 text-[16px] font-bold text-ink">{emp.name}</h2>
        <p className="text-[12.5px] text-ink-muted">{emp.position}</p>
        <div className="mt-3 flex flex-wrap items-center justify-center gap-2">
          <StatusBadge status={emp.status} />
          <Badge tone="neutral">{emp.employmentType}</Badge>
        </div>
      </div>

      <dl className="mt-5 space-y-3 border-t border-[#F0EDF8] pt-4 text-[12.5px]">
        {details.map(([Icon, label, value]) => (
          <div key={label} className="flex items-start gap-2.5">
            <Icon size={14} className="mt-0.5 shrink-0 text-brand/70" />
            <dt className="w-24 shrink-0 text-ink-muted">{label}</dt>
            <dd className="min-w-0 flex-1 break-words text-right font-medium text-ink">{value || '—'}</dd>
          </div>
        ))}
      </dl>

      <div className="mt-5 rounded-xl bg-[#FBFAFE] p-3.5 ring-1 ring-inset ring-[#ECE9F6]">
        <p className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">Emergency contact</p>
        <p className="mt-1.5 text-[13px] font-semibold text-ink">{contact?.name || 'Not provided'}</p>
        <p className="text-[12px] text-ink-muted">
          {contact ? contact.detail || 'No phone recorded' : 'No emergency contact on record'}
        </p>
      </div>
    </Card>
  );
}
