import Dropdown from '../common/Dropdown';
import { SlidersHorizontal, Check } from 'lucide-react';
import cn from '../../utils/cn';

export default function FilterDropdown({ label = 'Filter', options = [], value, onChange, allLabel = 'All' }) {
  const active = value && value !== 'All';
  return (
    <Dropdown
      trigger={
        <span
          className={cn(
            'inline-flex h-10 items-center gap-2 rounded-xl border px-3.5 text-[13px] font-semibold transition',
            active
              ? 'border-brand/40 bg-brand-pale text-brand-deep'
              : 'border-[#DDD8EE] bg-white text-ink hover:border-brand/40'
          )}
        >
          <SlidersHorizontal size={15} />
          {active ? value : label}
        </span>
      }
      items={[
        { label: allLabel, onClick: () => onChange('All'), icon: value === 'All' || !value ? Check : undefined },
        ...options.map((opt) => ({
          label: typeof opt === 'string' ? opt : opt.label,
          onClick: () => onChange(typeof opt === 'string' ? opt : opt.value),
          icon: value === (typeof opt === 'string' ? opt : opt.value) ? Check : undefined,
        })),
      ]}
    />
  );
}
