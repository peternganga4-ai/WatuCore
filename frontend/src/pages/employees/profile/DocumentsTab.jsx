import { Contact, Download, FileText, HeartPulse, ShieldCheck } from 'lucide-react';
import Card from '../../../components/common/Card';
import Button from '../../../components/common/Button';
import { dateShort } from '../../../utils/format';

/**
 * Placeholder document list; file storage is not connected yet.
 * The ID document uses `Contact` (an ID-card glyph): lucide-react 0.363 has no `IdCard`.
 */
export default function DocumentsTab({ emp, toast }) {
  const documents = [
    { name: 'Employment contract.pdf', type: 'Contract', date: emp.joiningDate, icon: FileText },
    { name: 'National ID copy.pdf', type: 'Identity', date: emp.joiningDate, icon: Contact },
    { name: 'Medical cover enrolment.pdf', type: 'Benefits', date: emp.joiningDate, icon: HeartPulse },
    { name: 'Signed code of conduct.pdf', type: 'Policy', date: emp.joiningDate, icon: ShieldCheck },
  ];
  return (
    <Card header={{ title: 'Documents', subtitle: 'Contracts, IDs and certificates' }}>
      <ul className="divide-y divide-[#F0EDF8]">
        {documents.map((d) => (
          <li key={d.name} className="flex items-center gap-3 py-3">
            <span className="grid h-9 w-9 place-items-center rounded-lg bg-brand-pale text-brand">
              <d.icon size={15} />
            </span>
            <div className="min-w-0 flex-1">
              <p className="truncate text-[13px] font-medium text-ink">{d.name}</p>
              <p className="text-[11px] text-ink-muted">
                {d.type} · {d.date ? dateShort(d.date) : 'Not dated'}
              </p>
            </div>
            <Button size="sm" variant="ghost" icon={Download}
              onClick={() => toast.info('File storage is not connected in this demo build.')}>
              Download
            </Button>
          </li>
        ))}
      </ul>
      <p className="mt-3 text-[11.5px] text-ink-muted">
        Document rows are placeholders — file uploads and secure storage connect to the backend
        in production.
      </p>
    </Card>
  );
}
