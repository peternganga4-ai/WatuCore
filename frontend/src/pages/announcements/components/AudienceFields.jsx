import { Select } from '../../../components/common/Input';
import { AUDIENCE_OPTIONS, ROLE_OPTIONS } from '../announcementForm';

/** Audience type plus the matching target picker (department, role or employee). */
export default function AudienceFields({ form, setForm, errors, lookups }) {
  const targets = {
    department: lookups.departments.map((d) => ({ value: String(d.id), label: d.name })),
    role: ROLE_OPTIONS,
    employee: lookups.employees.map((e) => ({ value: String(e.id), label: `${e.name} · ${e.employeeId}` })),
  }[form.audience];
  const labels = { department: 'Department', role: 'Role', employee: 'Employee' };
  return (
    <div className="grid gap-4 sm:grid-cols-2">
      <Select
        label="Audience"
        required
        options={AUDIENCE_OPTIONS}
        value={form.audience}
        error={errors.audience}
        // Changing the type clears the old target so it can never carry over.
        onChange={(e) => setForm({ ...form, audience: e.target.value, audienceRef: '' })}
      />
      {targets && (
        <Select
          label={labels[form.audience]}
          required
          placeholder={`Select a ${labels[form.audience].toLowerCase()}`}
          options={targets}
          value={form.audienceRef}
          error={errors.audienceRef}
          onChange={(e) => setForm({ ...form, audienceRef: e.target.value })}
        />
      )}
    </div>
  );
}
