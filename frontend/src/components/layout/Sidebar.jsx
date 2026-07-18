import { NavLink } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Newspaper, Brain, BarChart3, RotateCcw, MessageCircle,
  Bookmark, TrendingUp, Trophy, User, ChevronLeft, ChevronRight, Sparkles,
} from 'lucide-react';
import useAppStore from '../../stores/useAppStore';
import XPBar from '../gamification/XPBar';
import StreakCounter from '../gamification/StreakCounter';
import { useIsMobile } from '../../hooks/useMediaQuery';

const NAV_ITEMS = [
  { to: '/app/feed', icon: Newspaper, label: 'Feed' },
  { to: '/app/quiz', icon: Brain, label: 'Quiz' },
  { to: '/app/dashboard', icon: BarChart3, label: 'Dashboard' },
  { to: '/app/revision', icon: RotateCcw, label: 'Revision' },
  { to: '/app/tutor', icon: MessageCircle, label: 'AI Tutor' },
  { to: '/app/bookmarks', icon: Bookmark, label: 'Bookmarks' },
  { to: '/app/analytics', icon: TrendingUp, label: 'Analytics' },
  { to: '/app/leaderboard', icon: Trophy, label: 'Leaderboard' },
  { to: '/app/profile', icon: User, label: 'Profile' },
];

export default function Sidebar() {
  const { sidebarCollapsed, toggleSidebar, userName } = useAppStore();
  const isMobile = useIsMobile();

  if (isMobile) return null;

  return (
    <aside
      className={`glass-sidebar fixed top-0 left-0 h-full z-30 flex flex-col transition-all duration-250 ${
        sidebarCollapsed ? 'w-[72px]' : 'w-[var(--sidebar-width)]'
      }`}
    >
      <div className="flex items-center gap-3 px-4 h-[var(--header-height)] border-b border-[var(--border-color)]">
        <div className="w-9 h-9 rounded-xl gradient-bg flex items-center justify-center shrink-0">
          <Sparkles size={18} className="text-white" />
        </div>
        {!sidebarCollapsed && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="min-w-0">
            <p className="font-bold text-sm text-[var(--text-primary)] truncate">ExamSense AI</p>
            <p className="text-xs text-[var(--text-muted)] truncate">Hi, {userName}</p>
          </motion.div>
        )}
      </div>

      {!sidebarCollapsed && (
        <div className="px-4 py-3 space-y-3 border-b border-[var(--border-color)]">
          <XPBar compact />
          <StreakCounter compact />
        </div>
      )}

      <nav className="flex-1 overflow-y-auto py-3 px-2 space-y-0.5">
        {NAV_ITEMS.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-[var(--color-primary)]/10 text-[var(--color-primary)]'
                  : 'text-[var(--text-secondary)] hover:bg-[var(--border-subtle)] hover:text-[var(--text-primary)]'
              }`
            }
            title={sidebarCollapsed ? item.label : undefined}
          >
            <item.icon size={18} className="shrink-0" />
            {!sidebarCollapsed && <span>{item.label}</span>}
          </NavLink>
        ))}
      </nav>

      <button
        onClick={toggleSidebar}
        className="flex items-center justify-center gap-2 px-4 py-3 border-t border-[var(--border-color)] text-[var(--text-muted)] hover:text-[var(--text-primary)] hover:bg-[var(--border-subtle)] transition-colors text-sm"
      >
        {sidebarCollapsed ? <ChevronRight size={18} /> : (
          <>
            <ChevronLeft size={18} />
            <span>Collapse</span>
          </>
        )}
      </button>
    </aside>
  );
}
