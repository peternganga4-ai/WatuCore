import { Building2 } from 'lucide-react';
import SearchBar from '../../../components/tables/SearchBar';
import FilterDropdown from '../../../components/tables/FilterDropdown';
import Button from '../../../components/common/Button';
import { DEPARTMENTS, EMPLOYMENT_STATUS } from '../../../utils/constants';

const TYPES = ['Full-time', 'Part-time', 'Contract', 'Internship'];

/** Search, filters and the "showing N of M" summary above the directory table. */
export default function DirectoryFilters({ filters, filtered, total }) {
  const activeFilters = [filters.department !== 'All', filters.status !== 'All', filters.type !== 'All']
    .filter(Boolean).length;
  return (
    <>
      <div className="flex flex-col gap-3 border-b border-[#F0EDF8] p-4 lg:flex-row lg:items-center">
        <SearchBar
          value={filters.query}
          onChange={filters.setQuery}
          placeholder="Search by name, email, ID or position…"
          className="lg:max-w-sm lg:flex-1"
        />
        <div className="flex flex-wrap items-center gap-2 lg:ml-auto">
          <FilterDropdown label="Department" options={DEPARTMENTS} value={filters.department}
            onChange={filters.setDepartment} allLabel="All departments" />
          <FilterDropdown label="Status" options={EMPLOYMENT_STATUS} value={filters.status}
            onChange={filters.setStatus} allLabel="All statuses" />
          <FilterDropdown label="Type" options={TYPES} value={filters.type}
            onChange={filters.setType} allLabel="All types" />
          {(activeFilters > 0 || filters.query) && (
            <Button variant="ghost" size="sm" onClick={filters.clearFilters}>
              Clear
            </Button>
          )}
        </div>
      </div>

      <div className="flex items-center justify-between gap-2 px-4 py-3 text-[12.5px] text-ink-muted">
        <p>
          Showing <span className="font-semibold text-ink">{filtered.length}</span> of{' '}
          <span className="font-semibold text-ink">{total}</span> employees
        </p>
        <p className="hidden items-center gap-1.5 sm:flex">
          <Building2 size={13} /> {new Set(filtered.map((e) => e.department)).size} departments in view
        </p>
      </div>
    </>
  );
}
