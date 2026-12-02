import { useState } from 'react';
import { Megaphone, Plus } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Button from '../../components/common/Button';
import EmptyState from '../../components/common/EmptyState';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import { useAuth } from '../../context/AuthContext';
import { useUI } from '../../context/UIContext';
import { useAnnouncements } from './useAnnouncements';
import { audienceLabel } from './announcementForm';
import AnnouncementCard from './components/AnnouncementCard';
import AnnouncementEditor from './components/AnnouncementEditor';
import PublishConfirm from './components/PublishConfirm';
import DeleteConfirm from './components/DeleteConfirm';
import DiscussionModal from './engagement/DiscussionModal';
import EngagementModal from './engagement/EngagementModal';

// Shows management controls only; the API decides who may create or change announcements.
const MANAGER_ROLES = ['hr_manager', 'company_admin'];

/** Company announcements; HR managers and company admins can also draft, publish, edit and delete. */
export default function AnnouncementsPage() {
  const { role } = useAuth();
  const { toast } = useUI();
  const canManage = MANAGER_ROLES.includes(role);
  const manager = useAnnouncements(canManage, toast);
  const [deleting, setDeleting] = useState(null);
  const [discussing, setDiscussing] = useState(null);
  const [inspecting, setInspecting] = useState(null);
  const { data, loading, error, reload } = manager.list;

  if (loading) return <Loader label="Loading announcements…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  const controls = canManage ? { ...manager, askDelete: setDeleting } : null;
  const pendingId = manager.confirming?.id;
  const target = pendingId ? data.find((a) => a.id === pendingId) : manager.confirming?.payload;
  return (
    <div>
      <PageHeader
        title="Announcements"
        description="Company news, benefits updates and important reminders."
        actions={canManage && (
          <Button icon={Plus} onClick={() => manager.setEditing('new')}>New announcement</Button>
        )}
      />
      {data.length ? (
        <div className="grid gap-4 lg:grid-cols-2">
          {data.map((item) => (
            <AnnouncementCard key={item.id} item={item} manager={controls} toast={toast}
              onDiscuss={setDiscussing} onStats={setInspecting} />
          ))}
        </div>
      ) : (
        <section className="card">
          <EmptyState icon={Megaphone} title="No announcements yet"
            description={canManage
              ? 'Create one to share news with your organisation.'
              : 'Company news will appear here.'}
            actionLabel={canManage ? 'New announcement' : undefined}
            onAction={canManage ? () => manager.setEditing('new') : undefined} />
        </section>
      )}

      {discussing && (
        <DiscussionModal item={discussing} canModerate={canManage} toast={toast}
          onClose={() => setDiscussing(null)} />
      )}
      {canManage && inspecting && (
        <EngagementModal item={inspecting} onClose={() => setInspecting(null)} />
      )}
      {canManage && manager.editing && (
        <AnnouncementEditor key={manager.editing === 'new' ? 'new' : manager.editing.id} manager={manager} />
      )}
      {canManage && (
        <PublishConfirm manager={manager}
          audienceText={target ? `Audience: ${audienceLabel(target, manager.lookups)}` : ''} />
      )}
      {canManage && (
        <DeleteConfirm target={deleting} pending={manager.pending} onCancel={() => setDeleting(null)}
          onConfirm={() => manager.remove(deleting.id).then(() => setDeleting(null))} />
      )}
    </div>
  );
}
