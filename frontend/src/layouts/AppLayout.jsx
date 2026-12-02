import { Outlet, useLocation } from 'react-router-dom';
import { useEffect } from 'react';
import Sidebar from '../components/layout/Sidebar';
import Topbar from '../components/layout/Topbar';
import Footer from '../components/layout/Footer';
import ToastHost from '../components/layout/ToastHost';
import { useUI } from '../context/UIContext';
import usePendingLeaveCount from '../hooks/usePendingLeaveCount';

export default function AppLayout() {
  const { sidebarOpen, setSidebarOpen } = useUI();
  const { pathname } = useLocation();
  const pendingLeave = usePendingLeaveCount(); // fetched once, shared by both sidebars

  useEffect(() => {
    window.scrollTo({ top: 0 });
  }, [pathname]);

  useEffect(() => {
    const prev = document.body.style.overflow;
    if (sidebarOpen) document.body.style.overflow = 'hidden';
    return () => {
      document.body.style.overflow = prev;
    };
  }, [sidebarOpen]);

  return (
    <div className="flex min-h-screen bg-surface">
      <Sidebar pendingLeave={pendingLeave} />
      {sidebarOpen && <Sidebar mobile pendingLeave={pendingLeave} />}
      <div className="flex min-w-0 flex-1 flex-col">
        <Topbar />
        <main className="flex-1 px-4 py-5 sm:px-6 sm:py-7 lg:px-8">
          <div className="mx-auto w-full max-w-[1400px] animate-fade-in">
            <Outlet />
          </div>
        </main>
        <Footer variant="minimal" />
      </div>
      <ToastHost />
    </div>
  );
}
