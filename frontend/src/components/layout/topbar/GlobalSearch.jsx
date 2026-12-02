import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, Command } from 'lucide-react';
import Avatar from '../../common/Avatar';
import { useEmployeeSearch } from './useEmployeeSearch';

const INPUT = 'h-10 w-full rounded-xl border border-transparent bg-[#F5F3FB] pl-10 pr-16 text-sm text-ink '
  + 'placeholder:text-[#A5A2BC] transition focus:border-brand/30 focus:bg-white focus:ring-4 '
  + 'focus:ring-brand/10 focus:outline-none';
const SHORTCUT = 'pointer-events-none absolute right-2.5 top-1/2 hidden sm:flex -translate-y-1/2 '
  + 'items-center gap-0.5 rounded-md border border-[#E4E0F0] bg-white px-1.5 py-0.5 text-[10px] '
  + 'font-semibold text-[#A5A2BC]';
const RESULTS = 'absolute left-0 right-0 top-12 z-50 rounded-xl border border-[#ECE9F6] bg-white py-1.5 '
  + 'shadow-pop animate-scale-in';

/** Top-bar employee search; Ctrl/⌘+K focuses it. */
export default function GlobalSearch() {
  const navigate = useNavigate();
  const [query, setQuery] = useState('');
  const [focused, setFocused] = useState(false);
  // Results come from the scoped employee API, so each role finds only people it may see.
  const results = useEmployeeSearch(query);
  const searchRef = useRef(null);

  useEffect(() => {
    const onKey = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        searchRef.current?.focus();
      }
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, []);

  return (
    <div className="relative flex-1 max-w-md">
      <Search size={17} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-[#A5A2BC]" />
      <input
        ref={searchRef}
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        onFocus={() => setFocused(true)}
        // Delay so a click on a result (mousedown) lands before the list closes.
        onBlur={() => setTimeout(() => setFocused(false), 150)}
        placeholder="Search employees, pages…"
        className={INPUT}
        aria-label="Global search"
      />
      <span className={SHORTCUT}>
        <Command size={9} /> K
      </span>
      {focused && results.length > 0 && (
        <div className={RESULTS}>
          <p className="px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-ink-muted">Employees</p>
          {results.map((r) => (
            <button
              key={r.id}
              onMouseDown={() => navigate(`/app/employees/${r.id}`)}
              className="flex w-full items-center gap-2.5 px-3 py-2 text-left hover:bg-brand-pale transition"
            >
              <Avatar name={r.name} size="xs" />
              <span className="min-w-0">
                <span className="block truncate text-[13px] font-medium text-ink">{r.name}</span>
                <span className="block truncate text-[11px] text-ink-muted">
                  {r.position} · {r.department}
                </span>
              </span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
