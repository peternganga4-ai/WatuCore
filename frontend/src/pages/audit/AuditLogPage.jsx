import { SearchX, ScrollText } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import EmptyState from '../../components/common/EmptyState';
import ErrorState from '../../components/common/ErrorState';
import { Loader } from '../../components/common/Spinner';
import useAuditLogs from '../../hooks/useAuditLogs';
import useAuditDetail from '../../hooks/useAuditDetail';
import { auditListView } from '../../utils/auditLogResult';
import AuditLogFilters from './components/AuditLogFilters';
import AuditLogTable from './components/AuditLogTable';
import AuditDetailModal from './components/AuditDetailModal';

/**
 * The company audit trail for HR managers and company admins. The route guard only
 * shapes navigation: the API checks audit:view and limits rows to the caller's company.
 */
export default function AuditLogPage() {
  const audit = useAuditLogs();
  const detail = useAuditDetail();
  const { result } = audit;
  const view = auditListView(result, audit.query);
  return (
    <div>
      <PageHeader title="Audit log"
        description="Who changed what in your company, and when. Newest entries first." />
      <section className="card overflow-hidden">
        <AuditLogFilters searchText={audit.searchText} action={audit.query.action}
          onSearch={audit.search} onAction={audit.filterAction} />
        {view === 'loading' && <Loader label="Loading audit entries…" />}
        {view === 'error' && (
          <ErrorState title="The audit log could not be loaded" description={result.error}
            onRetry={audit.retry} />
        )}
        {view === 'empty' && (
          <EmptyState icon={ScrollText} title="No audit entries yet"
            description="Changes made in your company will be listed here." />
        )}
        {view === 'no-match' && (
          <EmptyState icon={SearchX} title="No entries match your search or filter"
            description="Try other words or another area." actionLabel="Clear search and filter"
            onAction={audit.clearFilters} />
        )}
        {view === 'ready' && (
          <AuditLogTable items={result.items} pagination={result.pagination}
            setPage={audit.setPage} onView={detail.open} />
        )}
      </section>
      <AuditDetailModal detail={detail} />
    </div>
  );
}
