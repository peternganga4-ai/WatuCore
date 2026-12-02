import { CalendarPlus, Download } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Button from '../../components/common/Button';
import ErrorState from '../../components/common/ErrorState';
import { Loader } from '../../components/common/Spinner';
import { exportToCsv } from '../../utils/export';
import { useUI } from '../../context/UIContext';
import { useAuth } from '../../context/AuthContext';
import { useLeaveData, useLeaveFilters } from './useLeaveData';
import { useApplyLeave, useLeaveCancel, useLeaveDecision } from './useLeaveActions';
import LeaveStats from './components/LeaveStats';
import LeaveCharts from './components/LeaveCharts';
import LeaveRequestsCard from './components/LeaveRequestsCard';
import ApplyLeaveModal from './components/ApplyLeaveModal';
import DecisionModal from './components/DecisionModal';
import CancelLeaveModal from './components/CancelLeaveModal';

const EXPORT_COLUMNS = [
  ['Employee', 'name'], ['Employee ID', 'employeeId'], ['Department', 'department'], ['Type', 'type'],
  ['Start', 'start'], ['End', 'end'], ['Days', 'days'], ['Status', 'status'], ['Approver', 'approver'],
  ['Reason', 'reason'],
];

/**
 * Leave screen: balances, request history and, for approver roles, decisions.
 * State lives here (above the loading and error returns) so filters and dialogs
 * survive a reload.
 */
export default function LeavePage() {
  const { toast } = useUI();
  const { role, user } = useAuth();
  // Shows the decision buttons only; the API enforces who may approve what.
  const canApprove = ['hr_manager', 'company_admin', 'dept_manager'].includes(role);

  const { data, loading, error, reload, setData } = useLeaveData(role);
  const requests = data?.requests || [];
  const types = data?.types || [];
  const filters = useLeaveFilters(requests, user);
  const apply = useApplyLeave({ types, reload, toast });
  const canceller = useLeaveCancel({ reload, toast });
  const decider = useLeaveDecision({ setData, toast });

  const exportRows = () => {
    if (!filters.filtered.length) return toast.warning('Nothing to export with the current filters.');
    exportToCsv('leave-requests', filters.filtered, EXPORT_COLUMNS);
    toast.success(`${filters.filtered.length} leave requests exported.`);
  };

  if (loading) return <Loader label="Loading leave…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  return (
    <div>
      <PageHeader
        title="Leave management"
        description="Balances, pending approvals and every request in one trail that payroll can trust."
        actions={
          <>
            <Button variant="outline" icon={Download} onClick={exportRows}>Export</Button>
            <Button icon={CalendarPlus} onClick={() => apply.setApplyOpen(true)}>Apply for leave</Button>
          </>
        }
      />

      <LeaveStats stats={filters.stats} />
      <LeaveCharts
        balances={data?.balances || []}
        stats={filters.stats}
        requestCount={requests.length}
        usage={data?.usage || []}
      />
      <LeaveRequestsCard
        filters={filters}
        requests={requests}
        types={types}
        canApprove={canApprove}
        onApply={() => apply.setApplyOpen(true)}
        onDecide={decider.setDecision}
        employeeRef={user?.employeeRef}
        onCancel={canceller.setCancelling}
      />

      <ApplyLeaveModal apply={apply} types={types} />
      <DecisionModal decider={decider} />
      <CancelLeaveModal canceller={canceller} />
    </div>
  );
}
