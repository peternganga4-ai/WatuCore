import { FileText } from 'lucide-react';
import Button from '../../../components/common/Button';
import SearchBar from '../../../components/tables/SearchBar';
import FilterDropdown from '../../../components/tables/FilterDropdown';
import DataTable from '../../../components/tables/DataTable';
import { compactNumber } from '../../../utils/format';

const amount = (className, sign = '') => (value) => (
  <span className={`tabular-nums text-[12.5px]${className}`}>{sign}{compactNumber(value)}</span>
);
const basic = amount('');
const gross = amount(' font-medium');
const deductions = amount(' text-danger', '-');
const net = amount(' font-bold text-ink');

/** The searchable payroll register with a payslip action per row. */
export default function RegisterTab({ filters, onOpenPayslip }) {
  return (
    <>
      <div className="flex flex-col gap-3 p-4 lg:flex-row lg:items-center">
        <SearchBar value={filters.query} onChange={filters.setQuery}
          placeholder="Search employee or staff ID…" className="lg:max-w-sm lg:flex-1" />
        <div className="flex flex-wrap gap-2 lg:ml-auto">
          <FilterDropdown label="Department" options={filters.departments} value={filters.deptFilter}
            onChange={filters.setDeptFilter} allLabel="All departments" />
        </div>
      </div>
      <DataTable
        pageSize={8}
        rows={filters.filtered}
        rowKey={(r) => r.id}
        emptyTitle="No payroll rows"
        emptyDescription="No employee matches this filter."
        columns={[
          { key: 'name', header: 'Employee', sortable: true, render: (r) => (
            <div>
              <p className="text-[13px] font-semibold text-ink">{r.name}</p>
              <p className="text-[11px] text-ink-muted">{r.employeeId} · {r.department}</p>
            </div>
          ) },
          { key: 'basic', header: 'Basic', sortable: true, align: 'right', render: (r) => basic(r.basic) },
          { key: 'gross', header: 'Gross', sortable: true, align: 'right', render: (r) => gross(r.gross) },
          { key: 'deductions', header: 'Deductions', sortable: true, align: 'right',
            render: (r) => deductions(r.deductions) },
          { key: 'net', header: 'Net pay', sortable: true, align: 'right', render: (r) => net(r.net) },
          {
            key: 'actions',
            header: '',
            align: 'right',
            render: (r) => (
              <Button size="sm" variant="ghost" icon={FileText} onClick={() => onOpenPayslip(r)}>
                Payslip
              </Button>
            ),
          },
        ]}
      />
    </>
  );
}
