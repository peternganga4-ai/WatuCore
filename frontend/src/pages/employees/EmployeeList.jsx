import { useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  UserPlus, Download, Users, UserCheck, UserX, Clock3, Eye, Pencil, UserMinus, MoreHorizontal, Building2,
} from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import StatCard from '../../components/common/StatCard';
import DataTable from '../../components/tables/DataTable';
import SearchBar from '../../components/tables/SearchBar';
import FilterDropdown from '../../components/tables/FilterDropdown';
import Button from '../../components/common/Button';
import Avatar from '../../components/common/Avatar';
import { StatusBadge } from '../../components/common/Badge';
import Modal from '../../components/common/Modal';
import Dropdown from '../../components/common/Dropdown';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import useAsync from '../../hooks/useAsync';
import { employeeService } from '../../services/employees';
import { DEPARTMENTS, EMPLOYMENT_STATUS } from '../../utils/constants';
import { dateShort } from '../../utils/format';
import { exportToCsv } from '../../utils/export';
import { useUI } from '../../context/UIContext';
import { useAuth } from '../../context/AuthContext';

export default function EmployeeList() {
  const navigate = useNavigate();
  const { toast } = useUI();
  const { role } = useAuth();
  const canManage = ['hr_manager', 'company_admin'].includes(role);

  const [query, setQuery] = useState('');
  const [department, setDepartment] = useState('All');
  const [status, setStatus] = useState('All');
  const [type, setType] = useState('All');
  const [target, setTarget] = useState(null);

  const { data: employees, setData, loading, error, reload } = useAsync(() => employeeService.list({ perPage: 200 }), []);

  const stats = useMemo(() => {
    const list = employees || [];
    const active = list.filter((e) => e.status === 'Active').length;
    return {
      total: list.length,
      active,
      probation: list.filter((e) => e.status === 'Probation').length,
      inactive: list.filter((e) => ['Deactivated', 'Suspended'].includes(e.status)).length,
      onLeave: list.filter((e) => e.status === 'On Leave').length,
    };
  }, [employees]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return (employees || []).filter((e) => {
      const matchesQuery =
        !q ||
        e.name.toLowerCase().includes(q) ||
        e.email.toLowerCase().includes(q) ||
        e.employeeId.toLowerCase().includes(q) ||
        e.position.toLowerCase().includes(q);
      const matchesDept = department === 'All' || e.department === department;
      const matchesStatus = status === 'All' || e.status === status;
      const matchesType = type === 'All' || e.employmentType === type;
      return matchesQuery && matchesDept && matchesStatus && matchesType;
    });
  }, [employees, query, department, status, type]);

  const handleExport = () => {
    if (!filtered.length) return toast.warning('There are no rows to export with the current filters.');
    exportToCsv(
      `employees-${new Date().toISOString().slice(0, 10)}`,
      filtered,
      [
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
      ]
    );
    toast.success(`${filtered.length} employee records exported to CSV.`);
  };

  const deactivate = async () => {
    if (!target) return;
    await employeeService.deactivate(target.id);
    setData((prev) => prev.map((e) => (e.id === target.id ? { ...e, status: 'Deactivated' } : e)));
    toast.success(`${target.name} has been deactivated.`, 'Employee deactivated');
    setTarget(null);
  };

  const columns = [
    {
      key: 'name',
      header: 'Employee',
      sortable: true,
      sortValue: (r) => r.name,
      render: (r) => (
        <div className="flex items-center gap-3">
          <Avatar name={r.name} size="sm" />
          <div className="min-w-0">
            <p className="truncate text-[13px] font-semibold text-ink">{r.name}</p>
            <p className="truncate text-[11.5px] text-ink-muted">{r.employeeId}</p>
          </div>
        </div>
      ),
    },
    { key: 'email', header: 'Email', sortable: true, render: (r) => <span className="text-[12.5px] text-ink-muted">{r.email}</span> },
    { key: 'department', header: 'Department', sortable: true },
    { key: 'position', header: 'Position', sortable: true, render: (r) => <span className="text-[12.5px]">{r.position}</span> },
    { key: 'joiningDate', header: 'Joined', sortable: true, render: (r) => <span className="text-[12.5px] text-ink-muted">{dateShort(r.joiningDate)}</span> },
    { key: 'status', header: 'Status', sortable: true, render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: '',
      align: 'right',
      render: (r) => (
        <div onClick={(e) => e.stopPropagation()} className="flex justify-end">
          <Dropdown
            trigger={<span className="grid h-8 w-8 place-items-center rounded-lg text-ink-muted hover:bg-brand-pale hover:text-brand transition"><MoreHorizontal size={16} /></span>}
            items={[
              { label: 'View profile', icon: Eye, onClick: () => navigate(`/app/employees/${r.id}`) },
              canManage && { label: 'Edit employee', icon: Pencil, onClick: () => navigate(`/app/employees/${r.id}?edit=1`) },
              canManage && { divider: true },
              canManage && {
                label: r.status === 'Deactivated' ? 'Already deactivated' : 'Deactivate',
                icon: UserMinus,
                danger: true,
                disabled: r.status === 'Deactivated',
                onClick: () => setTarget(r),
              },
            ].filter(Boolean)}
          />
        </div>
      ),
    },
  ];

  if (loading) return <Loader label="Loading employee directory…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  const activeFilters = [department !== 'All', status !== 'All', type !== 'All'].filter(Boolean).length;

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

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Total employees" value={stats.total} hint="With an employee record" icon={Users} tone="brand" />
        <StatCard label="Active" value={stats.active} hint="Currently working" icon={UserCheck} tone="success" />
        <StatCard label="On probation" value={stats.probation} hint="Probation period" icon={Clock3} tone="warning" />
        <StatCard label="Inactive" value={stats.inactive} hint="Deactivated or suspended" icon={UserX} tone="danger" />
      </div>

      <section className="card mt-5 overflow-hidden">
        <div className="flex flex-col gap-3 border-b border-[#F0EDF8] p-4 lg:flex-row lg:items-center">
          <SearchBar
            value={query}
            onChange={setQuery}
            placeholder="Search by name, email, ID or position…"
            className="lg:max-w-sm lg:flex-1"
          />
          <div className="flex flex-wrap items-center gap-2 lg:ml-auto">
            <FilterDropdown label="Department" options={DEPARTMENTS} value={department} onChange={setDepartment} allLabel="All departments" />
            <FilterDropdown label="Status" options={EMPLOYMENT_STATUS} value={status} onChange={setStatus} allLabel="All statuses" />
            <FilterDropdown label="Type" options={['Full-time', 'Part-time', 'Contract', 'Internship']} value={type} onChange={setType} allLabel="All types" />
            {(activeFilters > 0 || query) && (
              <Button
                variant="ghost"
                size="sm"
                onClick={() => {
                  setQuery('');
                  setDepartment('All');
                  setStatus('All');
                  setType('All');
                }}
              >
                Clear
              </Button>
            )}
          </div>
        </div>

        <div className="flex items-center justify-between gap-2 px-4 py-3 text-[12.5px] text-ink-muted">
          <p>
            Showing <span className="font-semibold text-ink">{filtered.length}</span> of{' '}
            <span className="font-semibold text-ink">{stats.total}</span> employees
          </p>
          <p className="hidden items-center gap-1.5 sm:flex">
            <Building2 size={13} /> {new Set(filtered.map((e) => e.department)).size} departments in view
          </p>
        </div>

        <DataTable
          columns={columns}
          rows={filtered}
          pageSize={8}
          rowKey={(r) => r.id}
          onRowClick={(r) => navigate(`/app/employees/${r.id}`)}
          emptyTitle="No employees match your filters"
          emptyDescription="Try a different department or clear the search to see the full directory."
          emptyAction={{ label: 'Clear filters', onClick: () => { setQuery(''); setDepartment('All'); setStatus('All'); setType('All'); } }}
        />
      </section>

      <Modal
        open={!!target}
        onClose={() => setTarget(null)}
        title="Deactivate employee"
        subtitle={target ? `${target.name} · ${target.employeeId}` : ''}
        footer={
          <>
            <Button variant="outline" onClick={() => setTarget(null)}>Cancel</Button>
            <Button variant="danger" icon={UserMinus} onClick={deactivate}>Deactivate employee</Button>
          </>
        }
      >
        <p className="text-[13.5px] leading-relaxed text-ink-muted">
          Deactivating ends access to the workspace and removes this person from future payroll runs.
          Their historical attendance, leave and payslip records are kept for compliance and audit.
        </p>
        <ul className="mt-4 space-y-2 rounded-xl bg-[#FBFAFE] p-4 text-[12.5px] text-ink-muted ring-1 ring-inset ring-[#ECE9F6]">
          <li>• Login access is revoked immediately.</li>
          <li>• Line manager and department records stay linked.</li>
          <li>• Reactivation is possible from the profile page.</li>
        </ul>
        <p className="mt-4 text-[11.5px] text-ink-muted">
          In production this action must be authorised again by the Flask API and written to the audit log.
        </p>
      </Modal>
    </div>
  );
}

