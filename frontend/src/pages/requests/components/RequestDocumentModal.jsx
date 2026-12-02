import { Send } from 'lucide-react';
import Modal from '../../../components/common/Modal';
import Button from '../../../components/common/Button';
import { Input, Select, Textarea } from '../../../components/common/Input';

/** HR asks an employee to provide a document of one category. */
export default function RequestDocumentModal({ requester, employees, categories }) {
  const { form, errors, set } = requester;
  return (
    <Modal open={!!form} onClose={requester.close} title="Request a document"
      subtitle="The employee is notified and can upload it from My Documents."
      footer={
        <>
          <Button variant="outline" onClick={requester.close}>Cancel</Button>
          <Button icon={Send} loading={requester.pending} disabled={requester.pending}
            onClick={requester.submit}>
            Send request
          </Button>
        </>
      }>
      {form && (
        <div className="space-y-4">
          <Select label="Employee" required value={form.employeeRef} onChange={set('employeeRef')}
            placeholder="Choose an employee" error={errors.employeeRef}
            options={employees.map((e) => ({ value: String(e.id), label: e.name }))} />
          <Select label="Category" required value={form.categoryId} onChange={set('categoryId')}
            placeholder="Choose a category" error={errors.categoryId}
            options={categories.filter((c) => c.isActive)
              .map((c) => ({ value: String(c.id), label: c.name }))} />
          <Input label="Due date (optional)" type="date" value={form.dueDate}
            error={errors.dueDate} onChange={set('dueDate')} />
          <Textarea label="Note (optional)" rows={3} maxLength={500} value={form.note}
            onChange={set('note')} />
        </div>
      )}
    </Modal>
  );
}
