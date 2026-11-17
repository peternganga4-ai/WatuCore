import { Outlet, Link, useLocation } from 'react-router-dom';
import { useEffect, useState } from 'react';
import { Menu, X, ArrowRight } from 'lucide-react';
import Logo from '../components/common/Logo';
import Footer from '../components/layout/Footer';
import Button from '../components/common/Button';
import cn from '../utils/cn';

const links = [
  { label: 'Features', to: '/#features' },
  { label: 'Modules', to: '/#modules' },
  { label: 'Security', to: '/#security' },
  { label: 'Pricing', to: '/#pricing' },
];

export default function PublicLayout() {
  const [open, setOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  const { pathname, hash } = useLocation();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8);
    window.addEventListener('scroll', onScroll);
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  useEffect(() => setOpen(false), [pathname]);
  useEffect(() => {
    if (pathname !== '/') return;
    if (!hash) {
      window.scrollTo({ top: 0 });
      return;
    }
    const sectionId = decodeURIComponent(hash.slice(1));
    requestAnimationFrame(() => {
      document.getElementById(sectionId)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  }, [pathname, hash]);

  return (
    <div className="min-h-screen flex flex-col bg-surface">
      <header
        className={cn(
          'sticky top-0 z-50 transition-all duration-300',
          scrolled ? 'bg-white/90 backdrop-blur-md shadow-[0_1px_0_#ECE9F6]' : 'bg-transparent'
        )}
      >
        <div className="mx-auto flex h-[72px] max-w-7xl items-center justify-between px-5 sm:px-8">
          <Logo to="/" />
          <nav className="hidden lg:flex items-center gap-1" aria-label="Main">
            {links.map((l) => (
              <Link
                key={l.label}
                to={l.to}
                className="rounded-lg px-3.5 py-2 text-[13.5px] font-medium text-ink-muted hover:bg-brand-pale hover:text-brand-deep transition"
              >
                {l.label}
              </Link>
            ))}
          </nav>
          <div className="hidden lg:flex items-center gap-2">
            <Button variant="ghost" size="sm" as={Link} to="/login">Sign in</Button>
            <Button size="sm" as={Link} to="/register" iconRight={ArrowRight}>Get started</Button>
          </div>
          <button
            className="lg:hidden rounded-xl p-2 text-ink hover:bg-brand-pale transition"
            onClick={() => setOpen((o) => !o)}
            aria-label="Toggle menu"
            aria-expanded={open}
          >
            {open ? <X size={22} /> : <Menu size={22} />}
          </button>
        </div>
        {open && (
          <div className="lg:hidden border-t border-[#ECE9F6] bg-white px-5 pb-5 pt-2 animate-fade-in">
            <nav className="flex flex-col">
              {links.map((l) => (
                <Link key={l.label} to={l.to} className="rounded-lg px-3 py-2.5 text-sm font-medium text-ink hover:bg-brand-pale">
                  {l.label}
                </Link>
              ))}
            </nav>
            <div className="mt-3 flex gap-2">
              <Button variant="outline" fullWidth as={Link} to="/login">Sign in</Button>
              <Button fullWidth as={Link} to="/register">Get started</Button>
            </div>
          </div>
        )}
      </header>

      <main className="flex-1">
        <Outlet />
      </main>
      <Footer />
    </div>
  );
}
