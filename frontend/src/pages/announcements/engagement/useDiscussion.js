import { useState } from 'react';
import useAsync, { useAction } from '../../../hooks/useAsync';
import { engagementService } from '../../../services/engagement';
import { toThreads } from '../../../utils/selfServiceRules';

/**
 * Public comments and the private threads this caller may see, for one
 * announcement. The two lists come from separate endpoints and never mix.
 */
export function useDiscussion(announcementId, toast) {
  const lists = useAsync(async () => {
    if (!announcementId) return { public: [], private: [] };
    const [open, closed] = await Promise.all([
      engagementService.comments(announcementId),
      engagementService.privateReplies(announcementId),
    ]);
    // The API returns flat lists; replies are grouped under their threads here.
    return { public: toThreads(open), private: toThreads(closed) };
  }, [announcementId]);
  const [draft, setDraft] = useState({ body: '', parentId: null });
  const post = useAction((payload) => engagementService.comment(announcementId, payload));
  const moderate = useAction(({ id, hidden }) => engagementService.moderate(id, hidden));

  const send = async (visibility) => {
    if (post.pending || !draft.body.trim()) return;
    try {
      await post.run({ body: draft.body.trim(), visibility, parentId: draft.parentId });
    } catch (err) {
      return toast.error(err?.message || 'Your message could not be posted.');
    }
    setDraft({ body: '', parentId: null });
    await lists.reload();
  };
  const toggleHidden = async (comment) => {
    try {
      await moderate.run({ id: comment.id, hidden: !comment.hidden });
      await lists.reload();
    } catch (err) {
      toast.error(err?.message || 'The comment could not be updated.');
    }
  };
  return { ...lists, draft, setDraft, send, sending: !!post.pending, toggleHidden };
}
