import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { employeeService } from '../../../services/employees';
import { defaultValues, fullSchema, stepFields, stepSchemas } from './employeeSchema';
import { steps } from './steps';

/** Departments for the picker; a load failure is shown on the field, not as a page error. */
function useDepartments() {
  const [departments, setDepartments] = useState([]);
  const [departmentsError, setDepartmentsError] = useState('');
  useEffect(() => {
    let active = true;
    employeeService.departments()
      .then((rows) => {
        if (active) {
          setDepartments(rows);
          setDepartmentsError('');
        }
      })
      .catch((err) => { if (active) setDepartmentsError(err?.message || 'Could not load departments.'); });
    return () => { active = false; };
  }, []);
  return { departments, departmentsError };
}

/** Wizard state, per-step validation and submission of a new employee. */
export function useAddEmployee(toast) {
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const [submitting, setSubmitting] = useState(false);
  const { departments, departmentsError } = useDepartments();
  const methods = useForm({ resolver: zodResolver(fullSchema), mode: 'onTouched', defaultValues });
  const values = methods.watch();

  const next = async () => {
    const fields = stepFields[step];
    const schema = stepSchemas[step];
    const ok = await methods.trigger(fields);
    if (!ok) return;
    // validate the step in isolation so a future-step error cannot block progress
    const slice = Object.fromEntries(fields.map((f) => [f, values[f]]));
    const parsed = schema.safeParse(slice);
    if (!parsed.success) {
      const issues = parsed.error.issues;
      issues.forEach((issue) => {
        methods.setError(issue.path[0], { type: 'manual', message: issue.message });
      });
      return;
    }
    setStep((s) => Math.min(steps.length - 1, s + 1));
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const back = () => {
    setStep((s) => Math.max(0, s - 1));
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const onSubmit = async (data) => {
    setSubmitting(true);
    try {
      const { departmentId, ...employee } = data;
      const departmentName = departments.find((department) => String(department.id) === departmentId)?.name;
      // New hires start on probation; the API sets the organisation from the caller.
      await employeeService.create({ ...employee, departmentId: Number(departmentId), status: 'Probation' });
      const who = data.firstName + ' ' + data.lastName;
      toast.success(
        who + ' was added to ' + (departmentName || 'the department') + '.',
        'Employee onboarded',
      );
      navigate('/app/employees');
    } catch (err) {
      toast.error(err?.message || 'Could not save the employee record.');
    } finally {
      setSubmitting(false);
    }
  };

  return { methods, values, step, setStep, next, back, onSubmit, submitting, departments, departmentsError };
}
