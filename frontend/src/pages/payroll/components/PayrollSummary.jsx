import { Wallet, TrendingDown, Users, CheckCircle2 } from 'lucide-react';
import StatCard from '../../../components/common/StatCard';
import ChartCard from '../../../components/charts/ChartCard';
import { GroupedBar, Donut } from '../../../components/charts';
import { currency } from '../../../utils/format';

const TREND_KEYS = [
  { key: 'gross', label: 'Gross', color: '#5B2BEF' },
  { key: 'net', label: 'Net', color: '#A78BFA' },
];

/** Run totals and the trend and deduction-mix charts (server figures only). */
export default function PayrollSummary({ totals, trend, deductionChart }) {
  return (
    <>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Gross payroll" value={currency(totals.gross || 0)}
          hint={`${totals.employees || 0} employees`} icon={Wallet} tone="brand" />
        <StatCard label="Total deductions" value={currency(totals.deductions || 0)}
          hint="PAYE + statutory + other" icon={TrendingDown} tone="danger" />
        <StatCard label="Net payable" value={currency(totals.net || 0)}
          hint="After all deductions" icon={CheckCircle2} tone="success" />
        <StatCard label="Headcount" value={totals.employees || 0}
          hint="On this run" icon={Users} tone="info" />
      </div>

      <div className="mt-5 grid gap-4 lg:grid-cols-3">
        <ChartCard
          title="Gross vs net by month"
          subtitle="Six month payroll trend"
          className="lg:col-span-2"
        >
          <GroupedBar data={trend} xKey="label" keys={TREND_KEYS} height={250}
            formatter={(v) => currency(v)} />
        </ChartCard>
        <ChartCard title="Deduction mix" subtitle="Where the deductions go">
          <Donut data={deductionChart} height={200} innerRadius={52} outerRadius={76}
            formatter={(v) => currency(v)} />
        </ChartCard>
      </div>
    </>
  );
}
