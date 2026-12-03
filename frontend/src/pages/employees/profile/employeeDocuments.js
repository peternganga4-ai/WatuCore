/**
 * Loads one employee's documents for the profile tab. The profile has already loaded
 * the employee, so a 404 (or 403) here means this account may not see their documents:
 * the API answers 404 on purpose so it never confirms what exists. Any other failure is
 * re-thrown so the tab keeps its normal error state and retry.
 */
export async function loadEmployeeDocuments(fetchDocuments) {
  try {
    return { restricted: false, documents: (await fetchDocuments()) || [] };
  } catch (err) {
    if (err?.status === 404 || err?.status === 403) return { restricted: true, documents: [] };
    throw err;
  }
}
