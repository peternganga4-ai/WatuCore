import { useState } from 'react';
import { UserPlus } from 'lucide-react';
import Modal from '../common/Modal';
import Button from '../common/Button';
import { Input, Select } from '../common/Input';
import EmployeeSelect from './EmployeeSelect';
import { adminService } from '../../services/admin';
import { useUI } from '../../context/UIContext';
import { applyEmployee, DEPT_MANAGER, eligibleEmployees } from '../../utils/employeeLinking';
import { announceDelivery } from '../../utils/invitationDelivery';

const EMPTY_FORM = { name: '', email: '', title: '', role: '', employeeRef: '' };

/** Invite a user, optionally linked to their employee record (required for department managers). */
export default function InviteUserModal({ open, onClose, roles, employees, onInvited }) {
  const { toast } = useUI();
  const [form, setForm] = useState(EMPTY_FORM);
  const [saving, setSaving] = useState(false);
  const [linkError, setLinkError] = useState('');
  const options = eligibleEmployees(employees, { role: form.role });
  const set = (field) => (event) => setForm({ ...form, [field]: event.target.value });

  const changeRole = (event) => {
    const role = event.target.value;
    // A new role may rule out the chosen employee (managers need a department), so drop it.
    const stillEligible = eligibleEmployees(employees, { role }).some((e) => e.id === form.employeeRef);
    setForm({ ...form, role, employeeRef: stillEligible ? form.employeeRef : '' });
  };

  const submit = async (event) => {
    event.preventDefault();
    if (saving) return;
    setSaving(true);
    setLinkError('');
    try {
      const result = await adminService.inviteUser({ ...form, employeeRef: form.employeeRef || undefined });
      announceDelivery(toast, result, form.email);
      setForm(EMPTY_FORM);
      onClose();
      await onInvited();
    } catch (err) {
      setLinkError(err?.errors?.employeeRef?.[0] || '');
      toast.error(err?.message || 'Could not invite this user.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <Modal open={open} onClose={onClose} title="Invite a user"
      subtitle="They will receive a secure link to activate their account. It expires in 24 hours."
      footer={<>
        <Button variant="outline" onClick={onClose}>Cancel</Button>
        <Button icon={UserPlus} loading={saving}
          onClick={() => document.getElementById('user-invite-form')?.requestSubmit()}>
          Send invitation
        </Button>
      </>}>
      <form id="user-invite-form" onSubmit={submit} className="space-y-4">
        <Input label="Full name" required value={form.name} onChange={set('name')} />
        <Input label="Email" type="email" required value={form.email} onChange={set('email')} />
        <Input label="Job title" value={form.title} onChange={set('title')} />
        <Select label="Role" required placeholder="Choose a role" value={form.role} onChange={changeRole}
          options={roles.map((role) => ({ value: role.key, label: role.name }))} />
        <EmployeeSelect employees={options} value={form.employeeRef} error={linkError}
          required={form.role === DEPT_MANAGER}
          onChange={(employee) => setForm(applyEmployee(form, employee))} />
        {form.role === DEPT_MANAGER && (
          <p className="text-[11.5px] text-ink-muted">
            Department managers must be linked to an employee who belongs to a department.
          </p>
        )}
      </form>
    </Modal>
  );
}
