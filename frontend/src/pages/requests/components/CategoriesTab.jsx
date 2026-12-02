import { useState } from 'react';
import { Pencil, Plus } from 'lucide-react';
import Badge from '../../../components/common/Badge';
import Button from '../../../components/common/Button';
import Modal from '../../../components/common/Modal';
import { Input, Switch } from '../../../components/common/Input';
import { useAction } from '../../../hooks/useAsync';
import { documentService } from '../../../services/documents';

const EMPTY = { name: '', description: '', employeeUploadable: false, isActive: true };

/** Document categories; "employee uploadable" lets staff add that kind without a request. */
export default function CategoriesTab({ directory, reloadDirectory, toast }) {
  const [editing, setEditing] = useState(null); // { id?, ...fields }
  const [error, setError] = useState('');
  const save = useAction((form) => documentService.saveCategory({
    name: form.name.trim(), description: form.description.trim() || null,
    employeeUploadable: form.employeeUploadable, isActive: form.isActive }, form.id));
  const set = (key, value) => setEditing((prev) => ({ ...prev, [key]: value }));
  const submit = async () => {
    if (save.pending) return;
    if (editing.name.trim().length < 2) return setError('Give the category a name.');
    try {
      await save.run(editing);
    } catch (err) {
      return setError(err?.errors?.name?.[0] || err?.message || 'The category could not be saved.');
    }
    toast.success('Category saved.');
    setEditing(null);
    await reloadDirectory();
  };
  const open = (category) => { setError(''); setEditing(category ? { ...category } : EMPTY); };
  return (
    <div>
      <div className="mb-3 flex justify-end">
        <Button icon={Plus} onClick={() => open(null)}>New category</Button>
      </div>
      <ul className="divide-y divide-[#F0EDF8]">
        {directory.categories.map((category) => (
          <li key={category.id} className="flex flex-wrap items-center gap-3 py-3">
            <div className="min-w-0 flex-1">
              <p className="text-[13px] font-medium text-ink">{category.name}</p>
              {category.description && (
                <p className="text-[11.5px] text-ink-muted">{category.description}</p>
              )}
            </div>
            {category.employeeUploadable && <Badge tone="info">Employees can upload</Badge>}
            {!category.isActive && <Badge tone="neutral">Inactive</Badge>}
            <Button size="sm" variant="outline" icon={Pencil} onClick={() => open(category)}>Edit</Button>
          </li>
        ))}
      </ul>
      <Modal open={!!editing} onClose={() => setEditing(null)}
        title={editing?.id ? 'Edit category' : 'New category'}
        footer={
          <>
            <Button variant="outline" onClick={() => setEditing(null)}>Cancel</Button>
            <Button loading={!!save.pending} disabled={!!save.pending} onClick={submit}>Save</Button>
          </>
        }>
        {editing && (
          <div className="space-y-4">
            <Input label="Name" required maxLength={80} value={editing.name} error={error}
              onChange={(e) => set('name', e.target.value)} />
            <Input label="Description (optional)" maxLength={300} value={editing.description || ''}
              onChange={(e) => set('description', e.target.value)} />
            <Switch checked={editing.employeeUploadable} label="Employees can upload"
              description="Without this, employees upload only when HR requests it."
              onChange={(value) => set('employeeUploadable', value)} />
            <Switch checked={editing.isActive} label="Active"
              onChange={(value) => set('isActive', value)} />
          </div>
        )}
      </Modal>
    </div>
  );
}
