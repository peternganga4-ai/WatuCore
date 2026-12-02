import { Menu } from 'lucide-react';
import { useUI } from '../../context/UIContext';
import GlobalSearch from './topbar/GlobalSearch';
import TopbarMenus from './topbar/TopbarMenus';

/** Sticky app header: mobile menu button, global search and account menus. */
export default function Topbar() {
  const { setSidebarOpen } = useUI();
  return (
    <header className="sticky top-0 z-40 bg-white/85 backdrop-blur-md border-b border-[#ECE9F6]">
      <div className="flex h-16 items-center gap-3 px-4 sm:px-6">
        <button
          onClick={() => setSidebarOpen(true)}
          className="lg:hidden rounded-xl p-2 text-ink-muted hover:bg-brand-pale hover:text-brand transition"
          aria-label="Open navigation"
        >
          <Menu size={20} />
        </button>

        <GlobalSearch />
        <TopbarMenus />
      </div>
    </header>
  );
}
