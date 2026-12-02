import { Printer } from 'lucide-react';
import PageHeader from '../../../components/layout/PageHeader';
import Button from '../../../components/common/Button';
import FilterDropdown from '../../../components/tables/FilterDropdown';
import { printDocument } from '../../../utils/export';
import { dateShort } from '../../../utils/format';
import { hrReportView } from '../hrReportView';
import HrReportStats from './HrReportStats';
import HrReportCharts from './HrReportCharts';
import DepartmentWorkforce from './DepartmentWorkforce';

const PERIODS = ['Last 6 months', 'This year'];
const PRINT_BODY = '<h1>Reports & Analytics</h1><p>Use the report export buttons to download workforce, '
  + 'attendance, payroll and leave data.</p>';

/** The full report for HR and company admins, filterable by period and department. */
export default function HrReports({ data, departments, period, setPeriod, department, setDepartment }) {
  const view = hrReportView(data, period, department);
  return (
    <div>
      <PageHeader
        title="Reports & Analytics"
        description="Workforce, attendance, payroll, leave and department insights in one place."
        actions={
          <>
            <FilterDropdown label="Period" options={PERIODS} value={period} onChange={setPeriod} />
            <FilterDropdown label="Department" options={departments.slice(1)} value={department}
              onChange={setDepartment} />
            <Button variant="outline" icon={Printer}
              onClick={() => printDocument('HRMS Reports', PRINT_BODY)}>
              Print
            </Button>
          </>
        }
      />

      <HrReportStats summary={data.summary} view={view} />
      <HrReportCharts view={view} runs={data.runs} period={period} department={department} />
      <DepartmentWorkforce view={view} />
      <p className="mt-3 text-[11px] text-ink-muted">
        Payroll figures are marked illustrative when configured with demo statutory tables.
        Report generated {dateShort(new Date().toISOString())}.
      </p>
    </div>
  );
}
