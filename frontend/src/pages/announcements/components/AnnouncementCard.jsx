import { Megaphone, Pencil, Send, Trash2 } from 'lucide-react';
import Badge from '../../../components/common/Badge';
import Button from '../../../components/common/Button';
import Card from '../../../components/common/Card';
import { dateLong } from '../../../utils/format';
import { STATUS_TONES, audienceLabel } from '../announcementForm';
import EngagementBar from '../engagement/EngagementBar';

/**
 * One announcement; managers also see its status, audience and actions. Live
 * announcements carry reactions, discussion and (if asked) acknowledgement.
 */
export default function AnnouncementCard({ item, manager, toast, onDiscuss, onStats }) {
  const canManage = !!manager;
  return (
    <Card header={{
      title: item.title,
      subtitle: dateLong(item.date),
      action: <Megaphone size={17} className="text-brand" />,
    }}>
      <div className="mb-3 flex flex-wrap items-center gap-2">
        <Badge tone="brand">{item.category}</Badge>
        {canManage && <Badge tone={STATUS_TONES[item.status] || 'neutral'} dot>{item.status}</Badge>}
        {canManage && (
          <span className="text-[11.5px] text-ink-muted">{audienceLabel(item, manager.lookups)}</span>
        )}
      </div>
      <p className="text-[13px] leading-relaxed text-ink-muted">{item.body}</p>
      <p className="mt-4 border-t border-[#F0EDF8] pt-3 text-[11.5px] text-ink-muted">
        Posted by <span className="font-semibold text-ink">{item.author}</span>
        {item.expiresOn && <> · Expires {dateLong(item.expiresOn)}</>}
      </p>
      {item.status === 'Published' && (
        <EngagementBar item={item} toast={toast} onDiscuss={() => onDiscuss(item)}
          onStats={canManage ? () => onStats(item) : null} />
      )}
      {canManage && (
        <div className="mt-3 flex flex-wrap justify-end gap-2">
          {item.status === 'Draft' && (
            <Button size="sm" icon={Send} onClick={() => manager.setConfirming({ id: item.id })}>
              Publish…
            </Button>
          )}
          <Button size="sm" variant="outline" icon={Pencil} onClick={() => manager.setEditing(item)}>
            Edit
          </Button>
          <Button size="sm" variant="ghost" icon={Trash2} onClick={() => manager.askDelete(item)}>
            Delete
          </Button>
        </div>
      )}
    </Card>
  );
}
