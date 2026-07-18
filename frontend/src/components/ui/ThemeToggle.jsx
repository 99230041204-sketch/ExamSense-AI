import { Sun, Moon } from 'lucide-react';
import { motion } from 'framer-motion';
import useAppStore from '../../stores/useAppStore';

export default function ThemeToggle({ className = '' }) {
  const { theme, toggleTheme } = useAppStore();
  const isDark = theme === 'dark';

  return (
    <button
      onClick={toggleTheme}
      className={`relative p-2 rounded-lg bg-[var(--border-subtle)] hover:bg-[var(--border-color)] transition-colors ${className}`}
      aria-label={`Switch to ${isDark ? 'light' : 'dark'} mode`}
    >
      <motion.div
        initial={false}
        animate={{ rotate: isDark ? 180 : 0 }}
        transition={{ duration: 0.3 }}
      >
        {isDark ? (
          <Moon size={18} className="text-[var(--color-primary-light)]" />
        ) : (
          <Sun size={18} className="text-amber-500" />
        )}
      </motion.div>
    </button>
  );
}
