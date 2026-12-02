import { FolderOpen, RefreshCw, Upload } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Button from '../../components/common/Button';
import Card from '../../components/common/Card';
import EmptyState from '../../components/common/EmptyState';
import ErrorState from '../../components/common/ErrorState';
import { Loader } from '../../components/common/Spinner';
import { useUI } from '../../context/UIContext';
import { useMyDocuments } from './useMyDocuments';
import { useDocumentUpload } from './useDocumentUpload';
import { useDocumentDownload } from './useDocumentDownload';
import { canReplace, openRequests } from './documentDisplay';
import DocumentList from './components/DocumentList';
import DocumentRequestsCard from './components/DocumentRequestsCard';
import UploadDocumentModal from './components/UploadDocumentModal';

/** The signed-in employee's own documents and HR's document requests. */
export default function MyDocumentsPage() {
  const { toast } = useUI();
  const { data, loading, error, reload } = useMyDocuments();
  const upload = useDocumentUpload({ employeeId: data?.employeeId, reload, toast });
  const files = useDocumentDownload(toast);
  if (loading) return <Loader label="Loading your documents…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;
  if (!data.employeeId) {
    return (
      <section className="card">
        <EmptyState icon={FolderOpen} title="No employee record linked"
          description="Ask HR to link your account to your employee record to manage documents." />
      </section>
    );
  }
  const { documents, requests, categories } = data;
  const uploadable = categories.filter((c) => c.employeeUploadable && c.isActive);
  // Answering a request may use an HR-only category; the API checks the request.
  const choices = upload.form?.requestId ? categories : uploadable;
  const replaceButton = (doc) => canReplace(doc, categories) && (
    <Button size="sm" variant="outline" icon={RefreshCw}
      onClick={() => upload.open({ categoryId: doc.categoryId, replaces: doc.id })}>
      Replace
    </Button>
  );
  return (
    <div>
      <PageHeader title="My documents"
        description="Your contracts, certificates and other HR documents, stored privately."
        actions={uploadable.length > 0 && (
          <Button icon={Upload} onClick={() => upload.open()}>Upload document</Button>
        )} />
      <DocumentRequestsCard requests={openRequests(requests)}
        onUpload={(r) => upload.open({ categoryId: r.categoryId, requestId: r.id })} />
      <Card header={{ title: 'Documents', subtitle: 'Status and HR feedback for each file' }}>
        <DocumentList documents={documents} onDownload={files.download}
          downloading={files.downloading} actions={replaceButton}
          emptyText="Upload a document or answer an HR request to get started." />
      </Card>
      <UploadDocumentModal upload={upload} categories={choices} />
    </div>
  );
}
