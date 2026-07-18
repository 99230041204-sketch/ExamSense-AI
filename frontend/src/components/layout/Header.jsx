import { useLocation } from 'react-router-dom';
import { Search, Command } from 'lucide-react';
import useAppStore from '../../stores/useAppStore';
import ThemeToggle from '../ui/ThemeToggle';
import NotificationBell from '../NotificationBell';
import DailyGoalRing from '../gamification/DailyGoalRing';
import XPBar from '../gamification/XPBar';

const PAGE_TITLES = {
  '/app/feed': 'News Feed',
  '/app/quiz': 'Quiz',
  '/app/dashboard': 'Dashboard',
  '/app/revision': 'Revision',
  '/app/tutor': 'AI Tutor',
  '/app/bookmarks': 'Bookmarks',
  '/app/analytics': 'Analytics',
  '/app/leaderboard': 'Leaderboard',
  '/app/profile': 'Profile',
};

export default function Header() {
  const location = useLocation();
  const { userId, setCommandPaletteOpen } = useAppStore();

  const title = location.pathname.startsWith('/app/article/')
    ? 'Article'
    : PAGE_TITLES[location.pathname] || 'ExamSense AI';

  return (
    <header className="glass-header sticky top-0 z-20 h-[var(--header-height)] flex items-center justify-between px-4 lg:px-6">
      <div className="min-w-0">
        <h1 className="text-lg font-bold text-[var(--text-primary)] truncate">{title}</h1>
      </div>

      <div className="flex items-center gap-2 lg:gap-3">
        <button
          onClick={() => document.getElementById('global-search')?.focus()}
          className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-lg bg-[var(--border-subtle)] text-[var(--text-muted)] text-sm hover:bg-[var(--border-color)] transition-colors"
        >
          <Search size={14} />
          <span>Search</span>
          <kbd className="text-[0.625rem] bg-[var(--bg-surface)] px-1.5 py-0.5 rounded border border-[var(--border-color)]">⌘/</kbd>
        </button>

        <button
          onClick={() => setCommandPaletteOpen(true)}
          className="hidden md:flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg bg-[var(--border-subtle)] text-[var(--text-muted)] text-sm hover:bg-[var(--border-color)] transition-colors"
          aria-label="Open command palette"
        >
          <Command size={14} />
          <kbd className="text-[0.625rem] bg-[var(--bg-surface)] px-1.5 py-0.5 rounded border border-[var(--border-color)]">⌘K</kbd>
        </button>

        <div className="hidden lg:block">
          <DailyGoalRing size={36} />
        </div>
        <div className="hidden xl:block w-32">
          <XPBar compact showLevel={false} />
        </div>

        <ThemeToggle />
        <NotificationBell userId={userId} />
      </div>
    </header>
  );
}
