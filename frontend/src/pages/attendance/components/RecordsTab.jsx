import SearchBar from '../../../components/tables/SearchBar';
import FilterDropdown from '../../../components/tables/FilterDropdown';
import DataTable from '../../../components/tables/DataTable';
import { recordColumns } from './recordColumns';

const STATUSES = ['Present', 'Late', 'Absent', 'On Leave'];

/** Today's records with search and filters; HR roles get a manual-entry shortcut. */
export default function RecordsTab({ filters, deptOptions, canManual, onManual }) {
  return (
    <>
      <div className="flex flex-col gap-3 p-4 lg:flex-row lg:items-center">
        <SearchBar value={filters.query} onChange={filters.setQuery}
          placeholder="Search employee or department…" className="lg:max-w-sm lg:flex-1" />
        <div className="flex flex-wrap gap-2 lg:ml-auto">
          <FilterDropdown label="Status" options={STATUSES} value={filters.status}
            onChange={filters.setStatus} allLabel="All statuses" />
          <FilterDropdown label="Department" options={deptOptions} value={filters.department}
            onChange={filters.setDepartment} allLabel="All departments" />
        </div>
      </div>
      <DataTable
        pageSize={8}
        rows={filters.filtered}
        // System "Absent" rows have no record id; employee and day identify them uniquely.
        rowKey={(r) => r.id ?? `absent-${r.employeeRef}-${r.date}`}
        emptyTitle="No attendance records match"
        emptyDescription={canManual
          ? 'Try clearing the filters or add a manual entry.'
          : 'Try clearing the filters.'}
        emptyAction={canManual ? { label: 'Add manual entry', onClick: onManual } : undefined}
        columns={recordColumns}
      />
    </>
  );
}
