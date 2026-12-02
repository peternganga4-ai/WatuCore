import { useState } from 'react';
import { useAction } from './useAsync';

/**
 * State for one approve/reject dialog. `decide(target, action, note)` calls the
 * API; on success `onDone()` runs (usually a reload). Double submits are ignored.
 */
export default function useDecision({ decide, onDone, toast, noun = 'Request' }) {
  const [target, setTarget] = useState(null);
  const [action, setAction] = useState('approve');
  const [note, setNote] = useState('');
  const run = useAction((args) => decide(...args));

  const open = (item, kind) => { setTarget(item); setAction(kind); setNote(''); };
  const close = () => setTarget(null);
  const submit = async () => {
    if (!target || run.pending) return;
    try {
      await run.run([target, action, note.trim() || null]);
    } catch (err) {
      return toast.error(err?.message || 'The decision could not be saved.');
    }
    toast.success(`${noun} ${action === 'approve' ? 'approved' : 'rejected'}.`);
    close();
    await onDone?.();
  };
  return { target, action, note, setNote, open, close, submit, pending: !!run.pending };
}
