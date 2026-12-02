import { useState } from 'react';
import { useAction } from '../../hooks/useAsync';
import { documentService } from '../../services/documents';
import { documentFileError } from '../../utils/selfServiceRules';

const EMPTY = { categoryId: '', title: '', file: null, requestId: null, replaces: null };

/**
 * Upload dialog state for one employee record. `open(preset)` can fix the
 * category (answering an HR request) or the document being replaced.
 */
export function useDocumentUpload({
  employeeId, reload, toast, successMessage = 'Document uploaded. HR will review it.',
}) {
  const [form, setForm] = useState(null);
  const [errors, setErrors] = useState({});
  const action = useAction((payload) => documentService.upload(employeeId, payload.file,
    payload.fields));

  const open = (preset = {}) => { setErrors({}); setForm({ ...EMPTY, ...preset }); };
  const close = () => setForm(null);
  const set = (key, value) => setForm((prev) => ({ ...prev, [key]: value }));

  const submit = async () => {
    if (action.pending) return;
    const found = {};
    if (!form.categoryId) found.categoryId = 'Choose a category.';
    const fileError = documentFileError(form.file);
    if (fileError) found.file = fileError;
    setErrors(found);
    if (Object.keys(found).length) return;
    const { file, categoryId, title, requestId, replaces } = form;
    try {
      await action.run({ file, fields: { categoryId, title, requestId, replaces } });
    } catch (err) {
      // The server's file check (type, signature, size) is the authority; show its reason.
      setErrors({ file: err?.errors?.file?.[0] });
      return toast.error(err?.message || 'The document could not be uploaded.');
    }
    toast.success(successMessage, 'Upload complete');
    close();
    await reload();
  };

  return { form, errors, open, close, set, submit, pending: !!action.pending };
}
