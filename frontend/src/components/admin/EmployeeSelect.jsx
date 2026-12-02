import { Select } from '../common/Input';
import { employeeLabel } from '../../utils/employeeLinking';

/**
 * Employee-record picker used when inviting a user and when linking an account.
 * `employees` comes from GET /admin/linkable-employees (this tenant's active,
 * unlinked records) already narrowed by utils/employeeLinking.
 */
export default function EmployeeSelect({ employees, value, onChange, required = false, error,
  label = 'Employee record', placeholder = 'No employee record' }) {
  return (
    <Select
      label={label}
      required={required}
      error={error}
      placeholder={placeholder}
      value={value ? String(value) : ''}
      options={employees.map((employee) => ({ value: String(employee.id), label: employeeLabel(employee) }))}
      onChange={(event) => onChange(employees.find((employee) => String(employee.id) === event.target.value))}
    />
  );
}
