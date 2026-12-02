import { useState } from 'react';
import { PlayCircle, Download } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Button from '../../components/common/Button';
import ErrorState from '../../components/common/ErrorState';
import { Loader } from '../../components/common/Spinner';
import { exportToCsv } from '../../utils/export';
import { useUI } from '../../context/UIContext';
import { useAuth } from '../../context/AuthContext';
import { usePayrollCharts, usePayrollData, useRegisterFilters } from './usePayrollData';
import { usePayslipViewer, useRunPayroll } from './usePayslipActions';
import MyPayslips from './components/MyPayslips';
import IllustrativeBanner from './components/IllustrativeBanner';
import PayrollSummary from './components/PayrollSummary';
import PayrollTabs from './components/PayrollTabs';
import PayslipModal from './components/PayslipModal';
import RunPayrollModal from './components/RunPayrollModal';

const REGISTER_COLUMNS = [
  ['Employee ID', 'employeeId'], ['Name', 'name'], ['Department', 'department'], ['Basic', 'basic'],
  ['Allowances', 'allowances'], ['Gross', 'gross'], ['PAYE', 'paye'], ['NSSF', 'nssf'], ['SHA', 'sha'],
  ['Housing Levy', 'ahl'], ['Other', 'other'], ['Total deductions', 'deductions'], ['Net pay', 'net'],
];

/**
 * Payroll screen. Employees see only their own payslips; payroll roles see the
 * register, runs and deduction setup. State lives here (above the loading and
 * error returns) so tabs, filters and dialogs survive a reload.
 */
export default function PayrollPage() {
  const { toast } = useUI();
  const { role } = useAuth();
  // Hides the button only; the API decides who may create a run.
  const canRun = ['hr_manager', 'company_admin', 'payroll_officer'].includes(role);

  const [tab, setTab] = useState('register');
  const { data, loading, error, reload } = usePayrollData(role);
  const register = data?.register?.rows || [];
  const filters = useRegisterFilters(register);
  const { deptChart, deductionChart } = usePayrollCharts(register);
  const viewer = usePayslipViewer(data, toast);
  const runner = useRunPayroll(toast);

  const exportRegister = () => {
    if (!filters.filtered.length) return toast.warning('There are no rows to export.');
    exportToCsv('payroll-register', filters.filtered, REGISTER_COLUMNS);
    toast.success(`${filters.filtered.length} payroll rows exported.`);
  };

  if (loading) return <Loader label="Loading payroll…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  if (role === 'employee') return <MyPayslips slips={data?.selfPayslips || []} viewer={viewer} />;

  return (
    <div>
      <PageHeader
        title="Payroll"
        description="Monthly runs, a full register and payslips employees can trust."
        actions={
          <>
            <Button variant="outline" icon={Download} onClick={exportRegister}>Export register</Button>
            {canRun && (
              <Button icon={PlayCircle} onClick={() => runner.setRunOpen(true)}>Process payroll</Button>
            )}
          </>
        }
      />

      {data?.register?.illustrative && <IllustrativeBanner />}

      <PayrollSummary totals={data?.totals || {}} trend={data?.trend || []} deductionChart={deductionChart} />

      <PayrollTabs
        tab={tab}
        setTab={setTab}
        data={data}
        register={register}
        filters={filters}
        deptChart={deptChart}
        viewer={viewer}
        toast={toast}
      />

      <PayslipModal viewer={viewer} />
      <RunPayrollModal runner={runner} employeeCount={register.length} />
    </div>
  );
}
