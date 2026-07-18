import { NavLink } from 'react-router-dom';
import { Newspaper, Brain, BarChart3, RotateCcw, User } from 'lucide-react';
import { useIsMobile } from '../../hooks/useMediaQuery';

const MOBILE_NAV = [
  { to: '/app/feed', icon: Newspaper, label: 'Feed' },
  { to: '/app/quiz', icon: Brain, label: 'Quiz' },
  { to: '/app/dashboard', icon: BarChart3, label: 'Dashboard' },
  { to: '/app/revision', icon: RotateCcw, label: 'Revision' },
  { to: '/app/profile', icon: User, label: 'Profile' },
];

export default function MobileNav() {
  const isMobile = useIsMobile();
  if (!isMobile) return null;

  return (
    <nav className="fixed bottom-0 left-0 right-0 z-30 glass-header border-t border-[var(--border-color)] flex items-center justify-around px-2 py-2 safe-area-pb">
      {MOBILE_NAV.map((item) => (
        <NavLink
          key={item.to}
          to={item.to}
          className={({ isActive }) =>
            `flex flex-col items-center gap-0.5 px-3 py-1.5 rounded-lg text-[0.625rem] font-medium transition-colors ${
              isActive
                ? 'text-[var(--color-primary)]'
                : 'text-[var(--text-muted)]'
            }`
          }
        >
          <item.icon size={20} />
          <span>{item.label}</span>
        </NavLink>
      ))}
    </nav>
  );
}
