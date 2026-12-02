import { Download, Building2 } from 'lucide-react';
import Button from '../../../components/common/Button';
import { exportWorkforce } from '../reportExports';

/** Headcount and active employees per department. */
export default function DepartmentWorkforce({ view }) {
  return (
    <section className="card mt-5 p-5">
      <div className="mb-4 flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="text-[15px] font-semibold text-ink">Department workforce</h2>
          <p className="mt-1 text-[12.5px] text-ink-muted">
            Current employee count and active status by department
          </p>
        </div>
        <Button size="sm" variant="outline" icon={Download}
          onClick={() => exportWorkforce(view.filteredPeople)}>
          Export workforce
        </Button>
      </div>
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {view.filteredHeadcount.map((item) => {
          const team = view.filteredPeople.filter((person) => person.department === item.label);
          const active = team.filter((person) => person.status === 'Active').length;
          return (
            <div key={item.label} className="rounded-xl border border-[#ECE9F6] p-4">
              <div className="flex items-center gap-2">
                <span className="h-2.5 w-2.5 rounded-full" style={{ background: item.color }} />
                <p className="min-w-0 flex-1 truncate text-[12.5px] font-semibold text-ink">{item.label}</p>
                <Building2 size={14} className="text-ink-muted" />
              </div>
              <p className="mt-3 text-[22px] font-bold leading-none text-ink">{team.length || item.value}</p>
              <p className="mt-1 text-[11.5px] text-ink-muted">{active} active employees</p>
            </div>
          );
        })}
      </div>
    </section>
  );
}
