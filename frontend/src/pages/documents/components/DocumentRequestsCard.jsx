import { Upload } from 'lucide-react';
import Badge from '../../../components/common/Badge';
import Button from '../../../components/common/Button';
import Card from '../../../components/common/Card';
import { dateShort } from '../../../utils/format';
import { REQUEST_TONES } from '../documentDisplay';

/** Documents HR has asked this employee for, with an upload action for each open one. */
export default function DocumentRequestsCard({ requests, onUpload }) {
  if (!requests.length) return null;
  return (
    <Card className="mb-5" header={{ title: 'Requested by HR',
      subtitle: 'Upload these documents to complete your record' }}>
      <ul className="divide-y divide-[#F0EDF8]">
        {requests.map((request) => (
          <li key={request.id} className="flex flex-wrap items-center gap-3 py-3">
            <div className="min-w-0 flex-1">
              <p className="text-[13px] font-medium text-ink">{request.category}</p>
              <p className="text-[11px] text-ink-muted">
                {request.dueDate ? `Due ${dateShort(request.dueDate)}` : 'No due date'}
                {request.note ? ` · ${request.note}` : ''}
              </p>
            </div>
            {request.overdue && <Badge tone="danger">Overdue</Badge>}
            <Badge tone={REQUEST_TONES[request.status] || 'neutral'} dot>{request.status}</Badge>
            {request.status === 'Requested' && (
              <Button size="sm" icon={Upload} onClick={() => onUpload(request)}>Upload</Button>
            )}
          </li>
        ))}
      </ul>
    </Card>
  );
}
