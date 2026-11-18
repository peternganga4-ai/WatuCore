import { Search, X } from 'lucide-react';
import cn from '../../utils/cn';

export default function SearchBar({ value, onChange, placeholder = 'Search…', className, id }) {
  return (
    <div className={cn('relative', className)}>
      <Search size={17} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-[#A5A2BC]" />
      <input
        id={id}
        type="search"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="field pl-10 pr-10"
        aria-label={placeholder}
      />
      {value && (
        <button
          onClick={() => onChange('')}
          className="absolute right-2.5 top-1/2 -translate-y-1/2 rounded-md p-1 text-[#A5A2BC] hover:text-ink hover:bg-brand-pale transition"
          aria-label="Clear search"
        >
          <X size={14} />
        </button>
      )}
    </div>
  );
}
