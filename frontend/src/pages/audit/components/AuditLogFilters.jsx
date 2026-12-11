import SearchBar from '../../../components/tables/SearchBar';
import FilterDropdown from '../../../components/tables/FilterDropdown';
import { ACTION_FILTERS, actionLabel, actionValue } from '../../../utils/auditLogQuery';

const LABELS = ACTION_FILTERS.map((filter) => filter.label);

/** Search (summary, person or action) and an area filter, both applied by the API. */
export default function AuditLogFilters({ searchText, action, onSearch, onAction }) {
  return (
    <div className="flex flex-col gap-3 border-b border-[#F0EDF8] p-4 sm:flex-row sm:items-center">
      <SearchBar
        id="audit-search"
        value={searchText}
        onChange={onSearch}
        placeholder="Search by summary, person or action"
        className="sm:max-w-sm sm:flex-1"
      />
      <FilterDropdown
        label="All areas"
        allLabel="All areas"
        options={LABELS}
        value={actionLabel(action) || 'All'}
        onChange={(label) => onAction(actionValue(label))}
      />
    </div>
  );
}
