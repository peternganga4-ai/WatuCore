import { Check, Clock } from 'lucide-react';
import ErrorState from '../../../components/common/ErrorState';
import Modal from '../../../components/common/Modal';
import { Loader } from '../../../components/common/Spinner';
import useAsync from '../../../hooks/useAsync';
import { engagementService } from '../../../services/engagement';
import { dateShort } from '../../../utils/format';

function Stat({ label, value }) {
  return (
    <div className="rounded-xl border border-[#ECE9F6] p-3">
      <p className="text-[11px] uppercase tracking-wide text-ink-muted">{label}</p>
      <p className="mt-1 text-[18px] font-bold text-ink">{value}</p>
    </div>
  );
}

/**
 * Engagement for announcement managers: totals and, when acknowledgement is
 * required, who has and has not acknowledged. Private message text is not shown here.
 */
export default function EngagementModal({ item, onClose }) {
  const data = useAsync(async () => {
    if (!item) return null;
    const [stats, people] = await Promise.all([
      engagementService.statistics(item.id), engagementService.acknowledgements(item.id),
    ]);
    return { stats, people };
  }, [item?.id]);
  const stats = data.data?.stats;
  const reactions = stats ? Object.values(stats.reactions).reduce((a, b) => a + b, 0) : 0;
  return (
    <Modal open={!!item} onClose={onClose} size="lg" title="Engagement" subtitle={item?.title}>
      {data.loading && <Loader label="Loading engagement…" />}
      {data.error && <ErrorState description={data.error} onRetry={data.reload} />}
      {stats && (
        <div className="space-y-4">
          <div className="grid gap-3 sm:grid-cols-4">
            <Stat label="Reached" value={stats.audience} />
            <Stat label="Read" value={stats.reads} />
            <Stat label="Reactions" value={reactions} />
            <Stat label="Comments" value={`${stats.publicComments} + ${stats.privateReplies} private`} />
          </div>
          {stats.requiresAcknowledgement && (
            <div>
              <p className="mb-2 text-[13px] font-semibold text-ink">
                Acknowledged {stats.acknowledged} of {stats.audience}
              </p>
              <ul className="max-h-[35vh] divide-y divide-[#F0EDF8] overflow-y-auto">
                {data.data.people.map((person) => (
                  <li key={person.userRef} className="flex items-center gap-2 py-2 text-[12.5px]">
                    {person.acknowledgedAt
                      ? <Check size={14} className="text-success" />
                      : <Clock size={14} className="text-warning" />}
                    <span className="flex-1 text-ink">{person.name}</span>
                    <span className="text-ink-muted">
                      {person.acknowledgedAt ? dateShort(person.acknowledgedAt)
                        : person.readAt ? 'Read, not acknowledged' : 'Not read'}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </Modal>
  );
}
