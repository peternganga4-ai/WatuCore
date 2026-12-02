import Tabs from '../../../components/common/Tabs';
import SearchBar from '../../../components/tables/SearchBar';
import FilterDropdown from '../../../components/tables/FilterDropdown';
import DataTable from '../../../components/tables/DataTable';
import LeaveTypesGrid from './LeaveTypesGrid';
import { requestColumns } from './requestColumns';

/** Tabbed request table (all / mine / by status) and the leave-type catalogue. */
export default function LeaveRequestsCard({
  filters, requests, types, canApprove, onApply, onDecide, employeeRef, onCancel,
}) {
  const { tab, stats } = filters;
  const emptyDescription = tab === 'mine'
    ? 'You have no leave requests yet — apply when you are ready.'
    : 'Nothing matches these filters.';
  return (
    <section className="card mt-4 overflow-hidden">
      <div className="border-b border-[#F0EDF8] px-4 pt-4">
        <Tabs
          active={tab}
          onChange={filters.setTab}
          tabs={[
            { value: 'all', label: 'All requests', count: requests.length },
            { value: 'mine', label: 'My requests' },
            { value: 'pending', label: 'Pending', count: stats.pending },
            { value: 'approved', label: 'Approved', count: stats.approved },
            { value: 'rejected', label: 'Rejected', count: stats.rejected },
            { value: 'types', label: 'Leave types' },
          ]}
        />
      </div>

      {tab === 'types' ? (
        <LeaveTypesGrid types={types} />
      ) : (
        <>
          <div className="flex flex-col gap-3 p-4 lg:flex-row lg:items-center">
            <SearchBar value={filters.query} onChange={filters.setQuery}
              placeholder="Search employee, department or reason…" className="lg:max-w-sm lg:flex-1" />
            <div className="flex flex-wrap gap-2 lg:ml-auto">
              <FilterDropdown label="Leave type" options={types.map((t) => t.name)} value={filters.typeFilter}
                onChange={filters.setTypeFilter} allLabel="All types" />
            </div>
          </div>
          <DataTable
            pageSize={8}
            rows={filters.filtered}
            rowKey={(r) => r.id}
            emptyTitle="No leave requests here"
            emptyDescription={emptyDescription}
            emptyAction={{ label: 'Apply for leave', onClick: onApply }}
            columns={requestColumns({ types, canApprove, onDecide, employeeRef, onCancel })}
          />
        </>
      )}
    </section>
  );
}
