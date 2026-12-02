import ChartCard, { LegendItem } from '../../../components/charts/ChartCard';
import { TrendArea, GroupedBar, Donut } from '../../../components/charts';
import Badge from '../../../components/common/Badge';

const TREND_KEYS = [
  { key: 'present', label: 'Present', color: '#5B2BEF' },
  { key: 'late', label: 'Late', color: '#F59E0B' },
  { key: 'absent', label: 'Absent', color: '#EF4444' },
];

/** Weekly attendance split, headcount by department and the monthly attendance rate. */
export default function AttendanceCharts({ trend, headcount, totalEmployees, rateTrend }) {
  return (
    <>
      <div className="mt-5 grid gap-5 lg:grid-cols-3">
        <ChartCard
          className="lg:col-span-2"
          title="Attendance trends"
          subtitle="Daily attendance split for the current week"
          action={<Badge tone="brand" dot>This week</Badge>}
          legend={
            <>
              <LegendItem color="#5B2BEF" label="Present" />
              <LegendItem color="#F59E0B" label="Late" />
              <LegendItem color="#EF4444" label="Absent" />
            </>
          }
        >
          <GroupedBar data={trend} keys={TREND_KEYS} height={272} />
        </ChartCard>

        <ChartCard
          title="Employee overview"
          subtitle={`${totalEmployees} people across ${headcount.length} departments`}
        >
          <Donut data={headcount} height={220} innerRadius={58} outerRadius={84} showLegend={false} />
          <ul className="mt-4 grid grid-cols-2 gap-x-4 gap-y-2">
            {headcount.map((d) => (
              <li key={d.label} className="flex items-center justify-between gap-2 text-[12px]">
                <span className="inline-flex min-w-0 items-center gap-1.5 text-ink-muted">
                  <span className="h-2 w-2 shrink-0 rounded-full" style={{ background: d.color }} />
                  <span className="truncate">{d.label}</span>
                </span>
                <span className="font-semibold text-ink">{d.value}</span>
              </li>
            ))}
          </ul>
        </ChartCard>
      </div>

      <div className="mt-5 grid gap-5 lg:grid-cols-3">
        <ChartCard
          className="lg:col-span-2"
          title="Attendance rate"
          subtitle="Monthly average across all employees"
          action={<span className="text-[11.5px] font-semibold text-success">Recorded monthly rate</span>}
        >
          <TrendArea data={rateTrend} height={214} formatter={(v) => `${v}%`} name="Attendance rate" />
        </ChartCard>
      </div>
    </>
  );
}
