import ChartCard from '../../../components/charts/ChartCard';
import Badge from '../../../components/common/Badge';
import { TrendArea } from '../../../components/charts';
import ClockCard from './ClockCard';

/** Arrivals-by-hour chart beside the clock card. */
export default function TodayPanel({ hourly, clock }) {
  return (
    <div className="mt-5 grid gap-4 lg:grid-cols-[1fr_340px]">
      <ChartCard
        title="Average arrival by hour"
        subtitle="How many people checked in during each hour today"
        action={<Badge tone="brand" dot>Live</Badge>}
      >
        {hourly.length ? (
          <TrendArea data={hourly} dataKey="checkIns" xKey="hour" color="#5B2BEF" height={230}
            name="Check-ins" />
        ) : (
          <p className="py-16 text-center text-[13px] text-ink-muted">No check-ins recorded yet today.</p>
        )}
      </ChartCard>

      <ClockCard clock={clock} />
    </div>
  );
}
