import useAsync from '../../hooks/useAsync';
import { authService } from '../../services/auth';
import { employeeService } from '../../services/employees';

/**
 * The signed-in account plus its own employee record. The API scopes
 * GET /employees/<id> so an employee can only ever load their own record;
 * personal details are included for self and HR only.
 */
export function useMyRecord() {
  return useAsync(async () => {
    const account = await authService.me();
    const employeeId = account.employee?.id;
    const record = employeeId ? await employeeService.get(employeeId) : null;
    return { account, record };
  }, []);
}
