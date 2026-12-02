import { useState } from 'react';
import { Link2 } from 'lucide-react';
import Modal from '../common/Modal';
import Button from '../common/Button';
import EmployeeSelect from './EmployeeSelect';
import { adminService } from '../../services/admin';
import { useUI } from '../../context/UIContext';
import { eligibleEmployees } from '../../utils/employeeLinking';

/** Link an existing account to its employee record (records with the same email only). */
export default function LinkEmployeeModal({ account, employees, onClose, onLinked }) {
  const { toast } = useUI();
  const [employee, setEmployee] = useState();
  const [saving, setSaving] = useState(false);
  const options = account ? eligibleEmployees(employees, { email: account.email }) : [];

  const link = async () => {
    if (!employee || saving) return;
    setSaving(true);
    try {
      await adminService.updateUser(account.id, { employeeRef: employee.id });
      toast.success(account.name + ' is now linked to ' + employee.name + '.');
      setEmployee(undefined);
      onClose();
      await onLinked();
    } catch (err) {
      toast.error(err?.message || 'Could not link this employee record.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <Modal open={Boolean(account)} onClose={onClose} title="Link employee record"
      subtitle={account ? 'Give ' + account.name + ' access to their own payslips, leave and profile.' : ''}
      footer={<>
        <Button variant="outline" onClick={onClose}>Cancel</Button>
        <Button icon={Link2} loading={saving} disabled={!employee} onClick={link}>Link record</Button>
      </>}>
      {options.length ? (
        <EmployeeSelect employees={options} value={employee?.id} onChange={setEmployee} required />
      ) : (
        <p className="text-[12.5px] text-ink-muted">
          No unlinked employee record uses {account?.email}. Create the employee record with this
          email, or correct the email on the existing record, then link it here.
        </p>
      )}
    </Modal>
  );
}
