import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { UserPlus, Download } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import DataTable from '../../components/tables/DataTable';
import Button from '../../components/common/Button';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import { employeeService } from '../../services/employees';
import { exportToCsv } from '../../utils/export';
import { useUI } from '../../context/UIContext';
import { useAuth } from '../../context/AuthContext';
import { useEmployeeDirectory } from './list/useEmployeeDirectory';
import { employeeColumns } from './list/employeeColumns';
import DirectoryStats from './list/DirectoryStats';
import DirectoryFilters from './list/DirectoryFilters';
import DeactivateModal from './list/DeactivateModal';

const EXPORT_COLUMNS = [
  ['Employee ID', 'employeeId'],
  ['Name', 'name'],
  ['Email', 'email'],
  ['Phone', 'phone'],
  ['Department', 'department'],
  ['Position', 'position'],
  ['Employment type', 'employmentType'],
  ['Status', 'status'],
  ['Joining date', 'joiningDate'],
  ['Location', 'location'],
];

/** The employee directory. Management actions are shown to HR roles only. */
export default function EmployeeList() {
  const navigate = useNavigate();
  const { toast } = useUI();
  const { role } = useAuth();
  const canManage = ['hr_manager', 'company_admin'].includes(role);
  const [target, setTarget] = useState(null);
  const { setData, loading, error, reload, stats, filtered, filters } = useEmployeeDirectory();

  const handleExport = () => {
    if (!filtered.length) return toast.warning('There are no rows to export with the current filters.');
    exportToCsv(`employees-${new Date().toISOString().slice(0, 10)}`, filtered, EXPORT_COLUMNS);
    toast.success(`${filtered.length} employee records exported to CSV.`);
  };

  const deactivate = async () => {
    if (!target) return;
    await employeeService.deactivate(target.id);
    setData((prev) => prev.map((e) => (e.id === target.id ? { ...e, status: 'Deactivated' } : e)));
    toast.success(`${target.name} has been deactivated.`, 'Employee deactivated');
    setTarget(null);
  };

  const columns = employeeColumns({ navigate, canManage, onDeactivate: setTarget });

  if (loading) return <Loader label="Loading employee directory…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  return (
    <div>
      <PageHeader
        title="Employees"
        description="Every person on the payroll, with their department, position and employment status."
        actions={
          <>
            <Button variant="outline" icon={Download} onClick={handleExport}>Export</Button>
            {canManage && <Button icon={UserPlus} as={Link} to="/app/employees/new">Add employee</Button>}
          </>
        }
      />

      <DirectoryStats stats={stats} />

      <section className="card mt-5 overflow-hidden">
        <DirectoryFilters filters={filters} filtered={filtered} total={stats.total} />
        <DataTable
          columns={columns}
          rows={filtered}
          pageSize={8}
          rowKey={(r) => r.id}
          onRowClick={(r) => navigate(`/app/employees/${r.id}`)}
          emptyTitle="No employees match your filters"
          emptyDescription="Try a different department or clear the search to see the full directory."
          emptyAction={{ label: 'Clear filters', onClick: filters.clearFilters }}
        />
      </section>

      <DeactivateModal target={target} onClose={() => setTarget(null)} onConfirm={deactivate} />
    </div>
  );
}
