import { useState } from 'react';
import { Check, Send, Trash2, Upload, X } from 'lucide-react';
import Button from '../../../components/common/Button';
import DecisionDialog from '../../../components/common/DecisionDialog';
import ErrorState from '../../../components/common/ErrorState';
import { Select } from '../../../components/common/Input';
import { Loader } from '../../../components/common/Spinner';
import useAsync from '../../../hooks/useAsync';
import useDecision from '../../../hooks/useDecision';
import { documentService } from '../../../services/documents';
import DocumentList from '../../documents/components/DocumentList';
import UploadDocumentModal from '../../documents/components/UploadDocumentModal';
import { useDocumentDownload } from '../../documents/useDocumentDownload';
import { useDocumentUpload } from '../../documents/useDocumentUpload';
import { useRequestDocument } from '../useRequestDocument';
import RequestDocumentModal from './RequestDocumentModal';

/** One employee's documents: review, remove, upload on their behalf, or request more. */
export default function EmployeeDocumentsTab({ directory, toast }) {
  const { employees, categories } = directory;
  const [employeeId, setEmployeeId] = useState('');
  const docs = useAsync(() => (employeeId ? documentService.forEmployee(employeeId)
    : Promise.resolve([])), [employeeId]);
  const files = useDocumentDownload(toast);
  const upload = useDocumentUpload({ employeeId, reload: docs.reload, toast,
    successMessage: "Document added to the employee's record." });
  const requester = useRequestDocument({ toast });
  const decision = useDecision({ toast, noun: 'Document', onDone: docs.reload,
    decide: (doc, action, note) => documentService.review(doc.id, action, note) });

  const remove = async (doc) => {
    if (!window.confirm(`Remove "${doc.title}" from this record?`)) return;
    try {
      await documentService.remove(doc.id);
      toast.success('Document removed.');
      await docs.reload();
    } catch (err) {
      toast.error(err?.message || 'The document could not be removed.');
    }
  };
  const actions = (doc) => (
    <>
      {doc.status === 'Uploaded' && (
        <>
          <Button size="sm" variant="success" icon={Check}
            onClick={() => decision.open(doc, 'approve')}>Approve</Button>
          <Button size="sm" variant="outline" icon={X}
            onClick={() => decision.open(doc, 'reject')}>Reject</Button>
        </>
      )}
      <Button size="sm" variant="ghost" icon={Trash2} onClick={() => remove(doc)}>Remove</Button>
    </>
  );
  return (
    <div>
      <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-end">
        <div className="sm:w-80">
          <Select label="Employee" value={employeeId} placeholder="Choose an employee"
            onChange={(e) => setEmployeeId(e.target.value)}
            options={employees.map((e) => ({ value: String(e.id), label: e.name }))} />
        </div>
        <div className="flex gap-2 sm:ml-auto">
          <Button variant="outline" icon={Send} onClick={() => requester.open(employeeId)}>
            Request document
          </Button>
          <Button icon={Upload} disabled={!employeeId} onClick={() => upload.open()}>Upload</Button>
        </div>
      </div>
      {!employeeId && <p className="text-[13px] text-ink-muted">Choose an employee to see documents.</p>}
      {employeeId && docs.loading && <Loader label="Loading documents…" />}
      {employeeId && docs.error && <ErrorState description={docs.error} onRetry={docs.reload} />}
      {employeeId && !docs.loading && !docs.error && (
        <DocumentList documents={docs.data} onDownload={files.download} actions={actions}
          downloading={files.downloading} emptyText="This employee has no documents yet." />
      )}
      <UploadDocumentModal upload={upload} categories={categories.filter((c) => c.isActive)} />
      <RequestDocumentModal requester={requester} employees={employees} categories={categories} />
      <DecisionDialog decision={decision} title="document" summary={decision.target?.title} />
    </div>
  );
}
