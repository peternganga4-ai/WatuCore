import { Wallet, CalendarDays, CalendarCheck } from 'lucide-react';
import PageHeader from '../../../components/layout/PageHeader';
import StatCard from '../../../components/common/StatCard';
import ChartCard from '../../../components/charts/ChartCard';
import { GroupedBar } from '../../../components/charts';
import { currency } from '../../../utils/format';
import { PAY_KEYS } from '../chartKeys';

const TH = 'pb-3';

/** Reports for payroll officers: payroll runs only. */
export default function PayrollReports({ data }) {
  const latest = data.runs[0];
  return (
    <div>
      <PageHeader
        title="Payroll reports"
        description="Payroll runs and payment totals from your organisation database."
      />
      <div className="grid gap-4 sm:grid-cols-3">
        <StatCard label="Payroll runs" value={data.runs.length} icon={Wallet} tone="brand"
          hint="Recorded periods" />
        <StatCard label="Latest gross" value={currency(latest?.gross || 0)} icon={CalendarDays} tone="dark"
          hint={latest?.period || 'No runs yet'} />
        <StatCard label="Latest net" value={currency(latest?.net || 0)} icon={CalendarCheck} tone="success"
          hint={latest?.status || 'No runs yet'} />
      </div>
      <ChartCard className="mt-5" title="Gross and net payroll" subtitle="Recorded payroll periods">
        <GroupedBar data={data.payroll} keys={PAY_KEYS} formatter={(value) => currency(value)} height={260} />
      </ChartCard>
      <section className="card mt-5 overflow-x-auto p-5">
        <h2 className="mb-4 text-[15px] font-semibold text-ink">Payroll history</h2>
        <table className="w-full min-w-[600px] text-left text-[12.5px]">
          <thead>
            <tr className="border-b border-[#ECE9F6] text-[11px] uppercase tracking-wide text-ink-muted">
              <th className={TH}>Period</th>
              <th className={TH}>Employees</th>
              <th className={TH}>Gross</th>
              <th className={TH}>Deductions</th>
              <th className={TH}>Net</th>
              <th className={TH}>Status</th>
            </tr>
          </thead>
          <tbody>
            {data.runs.map((run) => (
              <tr key={run.id} className="border-b border-[#F0EDF8]">
                <td className="py-3">{run.period}</td>
                <td>{run.employees}</td>
                <td>{currency(run.gross)}</td>
                <td>{currency(run.deductions)}</td>
                <td>{currency(run.net)}</td>
                <td>{run.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}
