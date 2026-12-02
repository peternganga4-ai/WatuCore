import { Eye, EyeOff, Lock, Reply } from 'lucide-react';
import Button from '../../../components/common/Button';
import { dateShort } from '../../../utils/format';

function Comment({ comment, canModerate, onToggle }) {
  return (
    <div className="rounded-xl bg-[#F8F7FC] px-3 py-2">
      <p className="flex items-center gap-1.5 text-[11.5px] text-ink-muted">
        {comment.visibility === 'private' && <Lock size={11} className="text-warning" />}
        <span className="font-semibold text-ink">{comment.author || 'Someone'}</span>
        · {dateShort(comment.createdAt)}
        {comment.hidden && <span className="text-warning">· hidden</span>}
        {canModerate && (
          <button type="button" className="ml-auto text-ink-muted hover:text-brand"
            aria-label={comment.hidden ? 'Restore comment' : 'Hide comment'}
            onClick={() => onToggle(comment)}>
            {comment.hidden ? <Eye size={13} /> : <EyeOff size={13} />}
          </button>
        )}
      </p>
      <p className="mt-1 whitespace-pre-wrap text-[13px] text-ink">
        {comment.body ?? 'This comment was hidden by a moderator.'}
      </p>
    </div>
  );
}

/** A first comment and its replies; "Reply" targets this thread. */
export default function CommentThread({ thread, canModerate, onToggle, onReply, replying }) {
  return (
    <li className="space-y-2">
      <Comment comment={thread} canModerate={canModerate} onToggle={onToggle} />
      {thread.replies.map((reply) => (
        <div key={reply.id} className="ml-6">
          <Comment comment={reply} canModerate={canModerate} onToggle={onToggle} />
        </div>
      ))}
      <Button size="sm" variant="ghost" icon={Reply} className="ml-6"
        onClick={() => onReply(replying ? null : thread.id)}>
        {replying ? 'Cancel reply' : 'Reply'}
      </Button>
    </li>
  );
}
