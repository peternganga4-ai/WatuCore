import { Clock3 } from 'lucide-react';
import Card from '../../../components/common/Card';
import Badge from '../../../components/common/Badge';
import ProgressBar from '../../../components/common/ProgressBar';
import { dateShort } from '../../../utils/format';

const goalTone = (status) => (
  status === 'At Risk' ? 'warning' : status === 'Completed' ? 'success' : 'brand'
);

/** Progress on the employee's current performance goals. */
export default function GoalsCard({ goals }) {
  return (
    <Card className="mt-5" header={{ title: 'Performance goals', subtitle: 'Progress on your current goals',
      action: <Badge tone="brand">{goals.length} goals</Badge> }}>
      <div className="grid gap-4 sm:grid-cols-2">
        {goals.map((goal) => (
          <div key={goal.id} className="rounded-xl border border-[#ECE9F6] p-4">
            <div className="flex items-start justify-between gap-3">
              <p className="text-[13px] font-semibold text-ink">{goal.title}</p>
              <Badge tone={goalTone(goal.status)}>{goal.status}</Badge>
            </div>
            <div className="mt-3 flex items-center gap-2">
              <ProgressBar value={goal.progress} />
              <span className="shrink-0 text-[11.5px] font-semibold text-ink-muted">{goal.progress}%</span>
            </div>
            <p className="mt-2 flex items-center gap-1 text-[11.5px] text-ink-muted">
              <Clock3 size={12} /> Due {dateShort(goal.due)}
            </p>
          </div>
        ))}
      </div>
    </Card>
  );
}
