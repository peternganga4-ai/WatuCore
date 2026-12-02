import { useEffect, useState } from 'react';
import { Smile } from 'lucide-react';
import Modal from '../../../components/common/Modal';
import Tabs from '../../../components/common/Tabs';
import EmptyState from '../../../components/common/EmptyState';
import ErrorState from '../../../components/common/ErrorState';
import { Loader } from '../../../components/common/Spinner';
import { REACTIONS, reactionByName } from './reactionTypes';
import { reactorTabs, reactorsFor, validTab } from './reactorGroups';
import { useReactors } from './useReactors';
import ReactorRow from './ReactorRow';

const ORDER = REACTIONS.map((reaction) => reaction.name);

function tabLabel(value) {
  if (value === 'all') return 'All';
  const { Icon, label } = reactionByName(value);
  return <span className="inline-flex items-center gap-1" title={label}><Icon size={13} />{label}</span>;
}

/** Instagram-style list of who reacted, grouped by reaction, newest first. */
export default function ReactorsModal({ item, open, initialTab, version, onClose, onCounts }) {
  const [tab, setTab] = useState(initialTab || 'all');
  const { data, loading, error, now, reload } = useReactors(item.id, open, version, onCounts);
  useEffect(() => { if (open) setTab(initialTab || 'all'); }, [open, initialTab]);

  const tabs = reactorTabs(data, ORDER);
  const current = data ? validTab(tabs, tab) : tab;
  const people = reactorsFor(data, current);
  let body;
  if (error) body = <ErrorState description={error} onRetry={reload} />;
  else if (!data) body = <Loader label="Loading reactions…" />;
  else if (!people.length) {
    body = <EmptyState icon={Smile} title="No reactions yet"
      description="Be the first to react to this announcement." />;
  } else {
    body = (
      <ul className="divide-y divide-[#F0EDF8]" aria-busy={loading}>
        {people.map((person) => (
          <ReactorRow key={person.id} person={person} timeZone={data.timezone} now={now} />
        ))}
      </ul>
    );
  }
  return (
    <Modal open={open} onClose={onClose} title="Reactions" subtitle={item.title} size="sm">
      {data?.total > 0 && (
        <Tabs variant="pill" className="mb-3" active={current} onChange={setTab}
          tabs={tabs.map((entry) => ({ ...entry, label: tabLabel(entry.value) }))} />
      )}
      {body}
    </Modal>
  );
}
