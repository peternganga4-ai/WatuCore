import { Download, FileText } from 'lucide-react';
import Badge from '../../../components/common/Badge';
import Button from '../../../components/common/Button';
import EmptyState from '../../../components/common/EmptyState';
import { dateShort } from '../../../utils/format';
import { DOCUMENT_TONES, fileSize } from '../documentDisplay';

/**
 * Documents with status, upload date and HR feedback. `actions(doc)` adds
 * per-row buttons (replace, review); downloads go through the API client.
 */
export default function DocumentList({ documents, onDownload, downloading, actions, emptyText }) {
  if (!documents.length) {
    return <EmptyState icon={FileText} title="No documents yet" description={emptyText} />;
  }
  return (
    <ul className="divide-y divide-[#F0EDF8]">
      {documents.map((doc) => (
        <li key={doc.id} className="flex flex-wrap items-center gap-3 py-3">
          <span className="grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-brand-pale text-brand">
            <FileText size={15} />
          </span>
          <div className="min-w-0 flex-1">
            <p className="truncate text-[13px] font-medium text-ink">{doc.title}</p>
            <p className="text-[11px] text-ink-muted">
              {doc.category} · {dateShort(doc.uploadedAt)} · {fileSize(doc.size)}
            </p>
            {doc.reviewNote && (
              <p className="mt-1 text-[11.5px] text-ink-muted">HR feedback: {doc.reviewNote}</p>
            )}
          </div>
          <Badge tone={DOCUMENT_TONES[doc.status] || 'neutral'} dot>{doc.status}</Badge>
          {actions?.(doc)}
          <Button size="sm" variant="ghost" icon={Download} loading={downloading === doc.id}
            onClick={() => onDownload(doc)}>
            Download
          </Button>
        </li>
      ))}
    </ul>
  );
}
