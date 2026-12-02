import useAsync from '../../hooks/useAsync';
import { authService } from '../../services/auth';
import { documentService } from '../../services/documents';

/**
 * The signed-in user's own documents, open document requests and categories.
 * The API returns only what this caller may see (own record, visible files).
 */
export function useMyDocuments() {
  return useAsync(async () => {
    const account = await authService.me();
    const employeeId = account.employee?.id;
    if (!employeeId) return { employeeId: null, documents: [], requests: [], categories: [] };
    const [documents, requests, categories] = await Promise.all([
      documentService.forEmployee(employeeId),
      documentService.requests(),
      documentService.categories(),
    ]);
    const own = requests.filter((r) => r.employeeRef === employeeId);
    return { employeeId, documents, requests: own, categories };
  }, []);
}
