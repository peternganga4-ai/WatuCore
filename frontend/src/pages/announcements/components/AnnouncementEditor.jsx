import { useState } from 'react';
import { Send, Save } from 'lucide-react';
import Button from '../../../components/common/Button';
import Modal from '../../../components/common/Modal';
import { Input, Switch, Textarea } from '../../../components/common/Input';
import {
  emptyForm, formFromAnnouncement, toPayload, todayIso, validateAnnouncement,
} from '../announcementForm';
import AudienceFields from './AudienceFields';

/** Create (save draft / publish) or edit an announcement. Editing never re-notifies. */
export default function AnnouncementEditor({ manager }) {
  const { editing, setEditing, lookups, pending } = manager;
  const existing = editing && editing !== 'new' ? editing : null;
  const [form, setForm] = useState(() => (existing ? formFromAnnouncement(existing) : emptyForm()));
  const [errors, setErrors] = useState({});
  const field = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  const submit = (kind) => {
    const found = validateAnnouncement(form);
    setErrors(found);
    if (Object.keys(found).length) return;
    if (existing) return manager.saveChanges(existing.id, toPayload(form));
    if (kind === 'draft') return manager.saveDraft(toPayload(form));
    return manager.setConfirming({ payload: toPayload(form) });
  };

  const footer = (
    <>
      <Button variant="outline" onClick={() => setEditing(null)}>Cancel</Button>
      {existing ? (
        <Button icon={Save} loading={pending} onClick={() => submit('save')}>Save changes</Button>
      ) : (
        <>
          <Button variant="outline" icon={Save} loading={pending} onClick={() => submit('draft')}>
            Save draft
          </Button>
          <Button icon={Send} disabled={pending} onClick={() => submit('publish')}>Publish…</Button>
        </>
      )}
    </>
  );
  return (
    <Modal open={!!editing} onClose={() => setEditing(null)} size="lg" footer={footer}
      title={existing ? 'Edit announcement' : 'New announcement'}
      subtitle={existing
        ? 'Changes do not send new notifications.'
        : 'Drafts stay private until you publish.'}>
      <div className="space-y-4">
        <Input label="Title" required value={form.title} error={errors.title} onChange={field('title')} />
        <Textarea label="Message" required rows={5} value={form.body} error={errors.body}
          onChange={field('body')} />
        <AudienceFields form={form} setForm={setForm} errors={errors} lookups={lookups} />
        <Input label="Expires on (optional)" type="date" min={todayIso()} value={form.expiresOn}
          error={errors.expiresOn} hint="Shown up to and including this date."
          onChange={field('expiresOn')} />
        <Switch checked={form.interactionsEnabled} label="Allow comments and reactions"
          onChange={(value) => setForm({ ...form, interactionsEnabled: value })} />
        <Switch checked={form.requiresAcknowledgement} label="Ask recipients to acknowledge"
          description="You can then see who has and has not acknowledged it."
          onChange={(value) => setForm({ ...form, requiresAcknowledgement: value })} />
      </div>
    </Modal>
  );
}
