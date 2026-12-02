import { Wallet } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import EmptyState from '../../components/common/EmptyState';
import ErrorState from '../../components/common/ErrorState';
import { Loader } from '../../components/common/Spinner';
import { useUI } from '../../context/UIContext';
import { useAuth } from '../../context/AuthContext';
import { usePayrollData } from './usePayrollData';
import { usePayslipViewer } from './usePayslipActions';
import MyPayslips from './components/MyPayslips';

/**
 * Personal payslips for any signed-in role with a linked employee record.
 * Self-service only: it always loads GET /payroll/me, which the API limits to the
 * caller's own released payslips; no payroll runs, register or admin controls here.
 */
export default function MyPayslipsPage() {
  const { toast } = useUI();
  const { user } = useAuth();
  const { data, loading, error, reload } = usePayrollData('employee'); // self-service request only
  const viewer = usePayslipViewer(data, toast);

  if (loading) return <Loader label="Loading your payslips…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;
  if (!user?.employeeRef) {
    return (
      <div>
        <PageHeader
          title="My payslips"
          description="View your payroll history and download a copy of each payslip."
        />
        <section className="card">
          <EmptyState icon={Wallet} title="No employee record linked"
            description={'Payslips appear here once an administrator links your account '
              + 'to your employee record.'} />
        </section>
      </div>
    );
  }
  return <MyPayslips slips={data?.selfPayslips || []} viewer={viewer} />;
}
