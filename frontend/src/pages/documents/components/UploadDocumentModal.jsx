import { Upload } from 'lucide-react';
import Modal from '../../../components/common/Modal';
import Button from '../../../components/common/Button';
import { Input, Select } from '../../../components/common/Input';
import { DOCUMENT_EXTENSIONS } from '../../../utils/selfServiceRules';

const ACCEPT = DOCUMENT_EXTENSIONS.map((ext) => `.${ext}`).join(',');

/** Upload (or replace) one document. `categories` are those this caller may choose. */
export default function UploadDocumentModal({ upload, categories }) {
  const { form, errors, set } = upload;
  const locked = !!(form?.requestId || form?.replaces);
  const options = categories.map((c) => ({ value: String(c.id), label: c.name }));
  return (
    <Modal open={!!form} onClose={upload.close}
      title={form?.replaces ? 'Replace document' : 'Upload document'}
      subtitle="PDF, PNG, JPG or DOCX, up to about 4 MB. Files are stored privately."
      footer={
        <>
          <Button variant="outline" onClick={upload.close}>Cancel</Button>
          <Button icon={Upload} loading={upload.pending} disabled={upload.pending}
            onClick={upload.submit}>
            Upload
          </Button>
        </>
      }>
      {form && (
        <div className="space-y-4">
          <Select label="Category" required value={String(form.categoryId)} disabled={locked}
            placeholder="Choose a category" options={options} error={errors.categoryId}
            onChange={(e) => set('categoryId', e.target.value)} />
          <Input label="Title (optional)" value={form.title} maxLength={160}
            onChange={(e) => set('title', e.target.value)} />
          <Input label="File" type="file" accept={ACCEPT} required error={errors.file}
            onChange={(e) => set('file', e.target.files?.[0] || null)} />
        </div>
      )}
    </Modal>
  );
}
