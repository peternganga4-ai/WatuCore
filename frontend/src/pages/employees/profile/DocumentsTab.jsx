import { Lock } from 'lucide-react';
import Card from '../../../components/common/Card';
import EmptyState from '../../../components/common/EmptyState';
import ErrorState from '../../../components/common/ErrorState';
import { Loader } from '../../../components/common/Spinner';
import useAsync from '../../../hooks/useAsync';
import { documentService } from '../../../services/documents';
import DocumentList from '../../documents/components/DocumentList';
import { useDocumentDownload } from '../../documents/useDocumentDownload';
import { loadEmployeeDocuments } from './employeeDocuments';

/**
 * This employee's stored documents. The API decides who may list and download them;
 * HR uploads, reviews and requests documents from Employee requests.
 */
export default function DocumentsTab({ employeeId, toast }) {
  const docs = useAsync(
    () => loadEmployeeDocuments(() => documentService.forEmployee(employeeId)), [employeeId]);
  const files = useDocumentDownload(toast);
  const ready = !docs.loading && !docs.error && docs.data;
  return (
    <Card header={{ title: 'Documents', subtitle: 'Contracts, IDs and certificates' }}>
      {docs.loading && <Loader label="Loading documents…" />}
      {docs.error && <ErrorState description={docs.error} onRetry={docs.reload} />}
      {ready && docs.data.restricted && (
        <EmptyState icon={Lock} title="Documents unavailable"
          description="Documents are not available for your account." />
      )}
      {ready && !docs.data.restricted && (
        <DocumentList documents={docs.data.documents} onDownload={files.download}
          downloading={files.downloading}
          emptyText="No documents have been added to this record yet." />
      )}
    </Card>
  );
}
