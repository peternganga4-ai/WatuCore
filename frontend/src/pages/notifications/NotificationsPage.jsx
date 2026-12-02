import { useState } from 'react';
import { Bell, CheckCheck } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import PageHeader from '../../components/layout/PageHeader';
import Button from '../../components/common/Button';
import FilterDropdown from '../../components/tables/FilterDropdown';
import NotificationItem from '../../components/common/NotificationItem';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import useAsync from '../../hooks/useAsync';
import { notificationService } from '../../services/notifications';
import { useUI } from '../../context/UIContext';
import { useNotifications } from '../../context/NotificationContext';

export default function NotificationsPage() {
  const navigate = useNavigate();
  const { toast } = useUI();
  // Keeps the sidebar and top-bar badge in step with changes made on this page.
  const { refresh } = useNotifications();
  const synced = () => refresh({ force: true });
  const [filter, setFilter] = useState('All');
  const { data, loading, error, reload } = useAsync(() => notificationService.list(), []);
  const [items, setItems] = useState(null);
  if (loading) return <Loader label="Loading notifications…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;
  const list = items || data;
  const categories = ['All', ...new Set(list.map((item) => item.category))];
  const visible = list.filter((item) => (filter === 'All' || item.category === filter));
  const markRead = async (id) => {
    await notificationService.markRead(id);
    // Updated in place so the list keeps its order; the badges re-sync from the server.
    setItems(list.map((item) => item.id === id ? { ...item, read: true } : item));
    synced();
  };
  const remove = async (id) => {
    await notificationService.remove(id);
    setItems(list.filter((item) => item.id !== id));
    synced();
  };
  const markAll = async () => {
    await notificationService.markAllRead();
    setItems(list.map((item) => ({ ...item, read: true })));
    synced();
    toast.success('All notifications marked as read.');
  };
  const open = (item) => { if (!item.read) markRead(item.id); navigate(item.link?.startsWith('/app') ? item.link : `/app${item.link || '/notifications'}`); };
  return (
    <div>
      <PageHeader title="Notifications" description="Updates and actions from across your HR workspace." actions={<><FilterDropdown label="Category" options={categories.slice(1)} value={filter} onChange={setFilter} /><Button variant="outline" icon={CheckCheck} onClick={markAll}>Mark all read</Button></>} />
      <section className="card overflow-hidden">
        <div className="flex items-center justify-between border-b border-[#F0EDF8] px-5 py-3"><span className="flex items-center gap-2 text-[12px] font-semibold text-ink-muted"><Bell size={14} /> {visible.length} notifications</span><span className="text-[11px] text-ink-muted">{list.filter((item) => !item.read).length} unread</span></div>
        {visible.length ? <div className="divide-y divide-[#F0EDF8]">{visible.map((item) => <NotificationItem key={item.id} item={item} onOpen={open} onMarkRead={markRead} onDelete={remove} />)}</div> : <div className="p-8 text-center text-[13px] text-ink-muted">No notifications in this category.</div>}
      </section>
    </div>
  );
}
