import { useState } from 'react';
import useAsync, { useAction } from '../../hooks/useAsync';
import { selfService } from '../../services/selfService';

/**
 * The caller's requests to change HR-controlled details, the fields that may be
 * requested (from the API), and the request dialog. Nothing changes until HR approves.
 */
export function useChangeRequests({ enabled, toast }) {
  const data = useAsync(async () => {
    if (!enabled) return { fields: [], requests: [] };
    const [fields, requests] = await Promise.all([
      selfService.changeFields(), selfService.changeRequests(),
    ]);
    return { fields, requests };
  }, [enabled]);
  const [form, setForm] = useState(null);
  const [errors, setErrors] = useState({});
  const send = useAction((payload) => selfService.requestChange(payload));
  const open = () => { setErrors({}); setForm({ field: '', value: '', reason: '' }); };
  const close = () => setForm(null);
  const set = (key) => (e) => setForm((prev) => ({ ...prev, [key]: e.target.value }));

  const submit = async () => {
    if (send.pending) return;
    if (!form.field) return setErrors({ field: 'Choose the detail to change.' });
    if (!form.value.trim()) return setErrors({ value: 'Enter the correct value.' });
    try {
      await send.run({ field: form.field, value: form.value.trim(),
        reason: form.reason.trim() || null });
    } catch (err) {
      const first = (key) => [].concat(err?.errors?.[key] || [])[0];
      // The API may report a value error under the requested field's own name.
      setErrors({ field: first('field'), value: first('value') || first(form.field) });
      return toast.error(err?.message || 'Your request could not be sent.');
    }
    toast.success('Request sent to HR. Your record changes once it is approved.');
    close();
    await data.reload();
  };
  const cancel = async (row) => {
    try {
      await selfService.cancelChange(row.id);
      toast.success('Request cancelled.');
      await data.reload();
    } catch (err) {
      toast.error(err?.message || 'The request could not be cancelled.');
    }
  };
  return { ...data, form, errors, open, close, set, submit, cancel, pending: !!send.pending };
}
