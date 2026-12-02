import { useState } from 'react';
import { useAction } from '../../hooks/useAsync';
import { documentService } from '../../services/documents';

/** "Request a document" dialog: HR asks one employee for one category. */
export function useRequestDocument({ toast, onDone }) {
  const [form, setForm] = useState(null);
  const [errors, setErrors] = useState({});
  const action = useAction((payload) => documentService.request(payload));
  const open = (employeeRef = '') => {
    setErrors({});
    setForm({ employeeRef: String(employeeRef), categoryId: '', note: '', dueDate: '' });
  };
  const close = () => setForm(null);
  const set = (key) => (e) => setForm((prev) => ({ ...prev, [key]: e.target.value }));
  const submit = async () => {
    if (action.pending) return;
    const found = {};
    if (!form.employeeRef) found.employeeRef = 'Choose an employee.';
    if (!form.categoryId) found.categoryId = 'Choose a category.';
    setErrors(found);
    if (Object.keys(found).length) return;
    try {
      // The API re-checks that both the employee and the category belong to this tenant.
      await action.run({ employeeRef: Number(form.employeeRef),
        categoryId: Number(form.categoryId), note: form.note.trim() || null,
        dueDate: form.dueDate || null });
    } catch (err) {
      setErrors({ dueDate: err?.errors?.dueDate?.[0] });
      return toast.error(err?.message || 'The request could not be sent.');
    }
    toast.success('Document requested. The employee has been notified.');
    close();
    await onDone?.();
  };
  return { form, errors, open, close, set, submit, pending: !!action.pending };
}
