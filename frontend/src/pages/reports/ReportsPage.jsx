import { useMemo, useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import { useReportsData } from './useReportsData';
import PayrollReports from './components/PayrollReports';
import DepartmentReports from './components/DepartmentReports';
import HrReports from './components/HrReports';

/** Reports, shaped by role: payroll-only, department-only, or the full HR view. */
export default function ReportsPage() {
  const [period, setPeriod] = useState('Last 6 months');
  const [department, setDepartment] = useState('All');
  const { role } = useAuth();
  const { data, loading, error, reload } = useReportsData(role);

  const departments = useMemo(
    () => ['All', ...new Set((data?.people || []).map((person) => person.department))],
    [data],
  );

  if (loading) return <Loader label="Loading reports…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  if (data.mode === 'payroll') return <PayrollReports data={data} />;
  if (data.mode === 'department') return <DepartmentReports data={data} />;
  return (
    <HrReports
      data={data}
      departments={departments}
      period={period}
      setPeriod={setPeriod}
      department={department}
      setDepartment={setDepartment}
    />
  );
}
