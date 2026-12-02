import Card from '../../../components/common/Card';
import ChartCard from '../../../components/charts/ChartCard';
import { GroupedBar, Donut } from '../../../components/charts';
import LeaveBalances from './LeaveBalances';

const USAGE_KEYS = [
  { key: 'approved', label: 'Approved', color: '#16A36A' },
  { key: 'pending', label: 'Pending', color: '#F59E0B' },
  { key: 'rejected', label: 'Rejected', color: '#EF4444' },
];

/** Balances, the request-outcome donut and monthly usage. */
export default function LeaveCharts({ balances, stats, requestCount, usage }) {
  const donutData = [
    { label: 'Approved', value: stats.approved, color: '#16A36A' },
    { label: 'Pending', value: stats.pending, color: '#F59E0B' },
    { label: 'Rejected', value: stats.rejected, color: '#EF4444' },
  ].filter((d) => d.value > 0);

  return (
    <>
      <div className="mt-5 grid gap-4 lg:grid-cols-3">
        <LeaveBalances balances={balances} />
        <ChartCard title="Request outcomes" subtitle="All requests on file">
          <Donut data={donutData} height={190} innerRadius={54} outerRadius={78} />
          <p className="mt-1 text-center text-[12px] text-ink-muted">{requestCount} requests in total</p>
        </ChartCard>
      </div>

      <Card
        className="mt-4"
        header={{ title: 'Leave usage by month', subtitle: 'Approved vs pending vs rejected' }}
      >
        <GroupedBar data={usage} xKey="label" keys={USAGE_KEYS} height={240} />
      </Card>
    </>
  );
}
