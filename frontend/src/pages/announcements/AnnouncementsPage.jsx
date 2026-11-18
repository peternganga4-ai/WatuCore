import { Megaphone } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Badge from '../../components/common/Badge';
import Card from '../../components/common/Card';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import useAsync from '../../hooks/useAsync';
import { notificationService } from '../../services/notifications';
import { dateLong } from '../../utils/format';

export default function AnnouncementsPage() {
  const { data, loading, error, reload } = useAsync(() => notificationService.announcements(), []);
  if (loading) return <Loader label="Loading announcements…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;
  return (
    <div>
      <PageHeader title="Announcements" description="Company news, benefits updates and important reminders." />
      <div className="grid gap-4 lg:grid-cols-2">{data.map((item) => <Card key={item.id} header={{ title: item.title, subtitle: dateLong(item.date), action: <Megaphone size={17} className="text-brand" /> }}><div className="mb-3"><Badge tone="brand">{item.category}</Badge></div><p className="text-[13px] leading-relaxed text-ink-muted">{item.body}</p><p className="mt-4 border-t border-[#F0EDF8] pt-3 text-[11.5px] text-ink-muted">Posted by <span className="font-semibold text-ink">{item.author}</span></p></Card>)}</div>
    </div>
  );
}
