import { useState } from 'react';
import { useAction } from '../../hooks/useAsync';
import { employeeService } from '../../services/employees';

const fromRecord = (record) => ({
  phone: record?.phone || '',
  personalEmail: record?.personalEmail || '',
  address: record?.address || '',
  county: record?.county || '',
  emergencyName: record?.emergency?.name || '',
  emergencyRelationship: record?.emergency?.relationship || '',
  emergencyPhone: record?.emergency?.phone || '',
});

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const blankToNull = (value) => (value.trim() ? value.trim() : null);

/**
 * Self-service edit of contact fields only. The API (employee_self_service)
 * refuses any other field for a self edit, so this form cannot widen access.
 */
export function useContactEdit({ record, reload, toast }) {
  const [form, setForm] = useState(null); // null = closed
  const [errors, setErrors] = useState({});
  const save = useAction((payload) => employeeService.update(record.id, payload));

  const open = () => { setErrors({}); setForm(fromRecord(record)); };
  const close = () => setForm(null);
  const set = (field) => (event) => setForm((prev) => ({ ...prev, [field]: event.target.value }));

  const submit = async () => {
    if (form.phone.trim() && !/^\+?[0-9 ()-]{7,20}$/.test(form.phone.trim())) {
      return setErrors({ phone: 'Enter a valid phone number, e.g. +254 712 345 678.' });
    }
    if (form.personalEmail.trim() && !EMAIL.test(form.personalEmail.trim())) {
      return setErrors({ personalEmail: 'Enter a valid email address.' });
    }
    try {
      await save.run({
        phone: blankToNull(form.phone), personalEmail: blankToNull(form.personalEmail),
        address: blankToNull(form.address),
        county: blankToNull(form.county),
        emergency: { name: blankToNull(form.emergencyName),
          relationship: blankToNull(form.emergencyRelationship),
          phone: blankToNull(form.emergencyPhone) },
      });
    } catch (err) {
      setErrors(err?.errors || {});
      return toast.error(err?.message || 'Your details could not be saved.');
    }
    toast.success('Your contact details were updated.');
    close();
    await reload();
  };

  return { form, errors, open, close, set, submit, pending: !!save.pending };
}
