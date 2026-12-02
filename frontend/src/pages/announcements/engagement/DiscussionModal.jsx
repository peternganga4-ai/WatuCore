import { useState } from 'react';
import { Lock, Send } from 'lucide-react';
import Button from '../../../components/common/Button';
import EmptyState from '../../../components/common/EmptyState';
import ErrorState from '../../../components/common/ErrorState';
import Modal from '../../../components/common/Modal';
import Tabs from '../../../components/common/Tabs';
import { Textarea } from '../../../components/common/Input';
import { Loader } from '../../../components/common/Spinner';
import { useDiscussion } from './useDiscussion';
import CommentThread from './CommentThread';

const EMPTY_DRAFT = { body: '', parentId: null };
const PRIVATE_BANNER = 'mt-3 flex items-start gap-2 rounded-xl bg-warning/10 px-3 py-2 text-[12px] '
  + 'text-[#B45309]';
const PRIVATE_NOTE = {
  manager: 'Private threads: each is visible only to the employee who started it, the author '
    + 'and HR. Replies here stay private.',
  member: 'Private reply: only you, the announcement author and HR can read this thread.',
};

/** Public discussion and private replies for one announcement, in separate tabs. */
export default function DiscussionModal({ item, canModerate, toast, onClose }) {
  const [tab, setTab] = useState('public');
  const talk = useDiscussion(item?.id, toast);
  const open = item?.interactionsEnabled !== false;
  const threads = talk.data?.[tab] || [];
  const isPrivate = tab === 'private';
  return (
    <Modal open={!!item} onClose={onClose} size="lg" title={item?.title || ''}
      subtitle="Discussion">
      <Tabs active={tab} onChange={(value) => { setTab(value); talk.setDraft(EMPTY_DRAFT); }}
        tabs={[{ value: 'public', label: 'Public comments' },
          { value: 'private', label: 'Private replies' }]} />
      {isPrivate && (
        <p className={PRIVATE_BANNER}>
          <Lock size={14} className="mt-0.5 shrink-0" />
          {PRIVATE_NOTE[canModerate ? 'manager' : 'member']}
        </p>
      )}
      <div className="mt-4 max-h-[45vh] overflow-y-auto">
        {talk.loading && <Loader label="Loading discussion…" />}
        {talk.error && <ErrorState description={talk.error} onRetry={talk.reload} />}
        {!talk.loading && !talk.error && !threads.length && (
          <EmptyState title={isPrivate ? 'No private replies' : 'No comments yet'}
            description={isPrivate ? 'Ask the author something privately.' : 'Start the conversation.'} />
        )}
        <ul className="space-y-4">
          {threads.map((thread) => (
            <CommentThread key={thread.id} thread={thread} canModerate={canModerate}
              onToggle={talk.toggleHidden} replying={talk.draft.parentId === thread.id}
              onReply={(parentId) => talk.setDraft({ ...talk.draft, parentId })} />
          ))}
        </ul>
      </div>
      {open ? (
        <div className="mt-4 space-y-2 border-t border-[#F0EDF8] pt-4">
          <Textarea rows={3} maxLength={2000} value={talk.draft.body}
            label={talk.draft.parentId ? 'Your reply' : isPrivate ? 'Private message' : 'Comment'}
            onChange={(e) => talk.setDraft({ ...talk.draft, body: e.target.value })} />
          <div className="flex justify-end">
            <Button icon={isPrivate ? Lock : Send} loading={talk.sending}
              disabled={talk.sending || !talk.draft.body.trim()}
              onClick={() => talk.send(isPrivate ? 'private' : 'public')}>
              {isPrivate ? 'Send privately' : 'Post publicly'}
            </Button>
          </div>
        </div>
      ) : (
        <p className="mt-4 text-[12px] text-ink-muted">Comments are switched off for this announcement.</p>
      )}
    </Modal>
  );
}
