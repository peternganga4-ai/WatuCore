import useAsync from '../../hooks/useAsync';
import { employeeService } from '../../services/employees';
import { documentService } from '../../services/documents';

/** Tenant employees (for names and search) and document categories, for HR screens. */
export function useEmployeeDirectory() {
  return useAsync(async () => {
    const [employees, categories] = await Promise.all([
      employeeService.list({ perPage: 200 }), documentService.categories(),
    ]);
    const names = Object.fromEntries(employees.map((e) => [e.id, e.name]));
    return { employees, categories, names };
  }, []);
}
