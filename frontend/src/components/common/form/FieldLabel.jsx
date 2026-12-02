/** The label above a form field, with a red asterisk when required. */
export default function FieldLabel({ htmlFor, label, required }) {
  if (!label) return null;
  return (
    <label htmlFor={htmlFor} className="label">
      {label} {required && <span className="text-danger">*</span>}
    </label>
  );
}
