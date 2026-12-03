import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, Download, Pencil } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Button from '../../components/common/Button';
import Tabs from '../../components/common/Tabs';
import ErrorState from '../../components/common/ErrorState';
import { Loader } from '../../components/common/Spinner';
import { exportToCsv } from '../../utils/export';
import { useUI } from '../../context/UIContext';
import { useAuth } from '../../context/AuthContext';
import { useEmployeeProfile } from './profile/useEmployeeProfile';
import IdentityCard from './profile/IdentityCard';
import OverviewTab from './profile/OverviewTab';
import EmploymentTab from './profile/EmploymentTab';
import { AttendanceHistory, LeaveHistory } from './profile/HistoryTabs';
import PerformanceTab from './profile/PerformanceTab';
import DocumentsTab from './profile/DocumentsTab';
import { grossPay } from './profile/overviewFacts';

const EXPORT_COLUMNS = [
  ['Employee ID', 'employeeId'], ['Name', 'name'], ['Email', 'email'], ['Phone', 'phone'],
  ['Department', 'department'], ['Position', 'position'], ['Employment type', 'employmentType'],
  ['Status', 'status'], ['Joining date', 'joiningDate'], ['Location', 'location'],
  ['Basic salary', 'basicSalary'],
];
const BACK_LINK = 'inline-flex items-center gap-1.5 text-[12.5px] font-medium text-ink-muted '
  + 'hover:text-brand transition';

/** One employee's record. Editing is offered to HR roles; the API enforces it. */
export default function EmployeeProfile() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { toast } = useUI();
  const { role } = useAuth();
  const canManage = ['hr_manager', 'company_admin'].includes(role);
  const [tab, setTab] = useState('overview');
  const { data, loading, error, reload, tabs } = useEmployeeProfile(id);
  const emp = data?.employee;

  if (loading) return <Loader label="Loading employee profile…" />;
  if (error) return <ErrorState title="Employee not found" description={error} onRetry={reload} />;
  if (!emp) {
    return (
      <ErrorState title="Employee not found" description="This employee record may have been removed." />
    );
  }

  const gross = grossPay(emp); // null when the API withholds salary from this role

  const exportProfile = () => {
    exportToCsv(`employee-${emp.employeeId}`, [emp], EXPORT_COLUMNS);
    toast.success('Employee record exported to CSV.');
  };

  return (
    <div>
      <div className="mb-4">
        <Link to="/app/employees" className={BACK_LINK}>
          <ArrowLeft size={14} /> Back to employees
        </Link>
      </div>

      <PageHeader
        title={emp.name}
        description={`${emp.position} · ${emp.department}`}
        actions={
          <>
            <Button variant="outline" icon={Download} onClick={exportProfile}>Export</Button>
            {canManage && (
              <Button icon={Pencil} onClick={() => navigate(`/app/employees/${id}?edit=1`)}>
                Edit profile
              </Button>
            )}
          </>
        }
      />

      <div className="grid gap-5 lg:grid-cols-[320px_1fr]">
        <IdentityCard emp={emp} />

        <div>
          <Tabs tabs={tabs} active={tab} onChange={setTab} />

          <div className="mt-4 space-y-4">
            {tab === 'overview' && <OverviewTab emp={emp} data={data} gross={gross} />}
            {tab === 'employment' && <EmploymentTab emp={emp} gross={gross} />}
            {tab === 'attendance' && <AttendanceHistory records={data.attendance} />}
            {tab === 'leave' && <LeaveHistory requests={data.leave} />}
            {tab === 'performance' && <PerformanceTab reviews={data.performance} />}
            {tab === 'documents' && <DocumentsTab employeeId={id} toast={toast} />}
          </div>
        </div>
      </div>
    </div>
  );
}
