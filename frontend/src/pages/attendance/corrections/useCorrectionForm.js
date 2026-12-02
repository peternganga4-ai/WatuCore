import { useState } from 'react';
import { useAction } from '../../../hooks/useAsync';
import { selfService } from '../../../services/selfService';
import { correctionErrors } from '../../../utils/selfServiceRules';

const EMPTY = { date: '', kind: '', checkIn: '', checkOut: '', reason: '' };

/** The "Request a correction" dialog. The API repeats every check and owns the outcome. */
export function useCorrectionForm({ toast, onDone }) {
  const [form, setForm] = useState(null);
  const [errors, setErrors] = useState({});
  const action = useAction((payload) => selfService.requestCorrection(payload));
  const open = () => { setErrors({}); setForm(EMPTY); };
  const close = () => setForm(null);
  const set = (key) => (e) => setForm((prev) => ({ ...prev, [key]: e.target.value }));

  const submit = async () => {
    if (action.pending) return;
    const found = correctionErrors(form);
    if (!form.date) found.date = 'Choose the day to correct.';
    setErrors(found);
    if (Object.keys(found).length) return;
    try {
      await action.run({ date: form.date, kind: form.kind, checkIn: form.checkIn || null,
        checkOut: form.checkOut || null, reason: form.reason.trim() });
    } catch (err) {
      const fields = err?.errors || {};
      // The API sends each field's errors as a list; the form shows the first one.
      setErrors(Object.fromEntries(Object.entries(fields).map(([k, v]) => [k, [].concat(v)[0]])));
      return toast.error(err?.message || 'Your request could not be sent.');
    }
    toast.success('Correction requested. Your reviewer has been notified.');
    close();
    await onDone?.();
  };
  return { form, errors, open, close, set, submit, pending: !!action.pending };
}
