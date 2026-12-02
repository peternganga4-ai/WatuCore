/** Heading at the top of each wizard step. */
export default function SectionTitle({ title, subtitle }) {
  return (
    <div className="mb-5 border-b border-[#F0EDF8] pb-4">
      <h3 className="text-[15px] font-semibold text-ink">{title}</h3>
      <p className="mt-1 text-[12.5px] text-ink-muted">{subtitle}</p>
    </div>
  );
}
