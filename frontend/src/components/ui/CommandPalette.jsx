import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { Search, Newspaper, Brain, BarChart3, RotateCcw, MessageCircle, Bookmark, TrendingUp, Trophy, User } from 'lucide-react';
import useAppStore from '../../stores/useAppStore';

const COMMANDS = [
  { id: 'feed', label: 'Go to Feed', icon: Newspaper, path: '/app/feed', shortcut: '⌘1' },
  { id: 'quiz', label: 'Take a Quiz', icon: Brain, path: '/app/quiz', shortcut: '⌘2' },
  { id: 'dashboard', label: 'Dashboard', icon: BarChart3, path: '/app/dashboard', shortcut: '⌘3' },
  { id: 'revision', label: 'Revision Panel', icon: RotateCcw, path: '/app/revision', shortcut: '⌘4' },
  { id: 'tutor', label: 'AI Tutor', icon: MessageCircle, path: '/app/tutor', shortcut: '⌘5' },
  { id: 'bookmarks', label: 'Bookmarks', icon: Bookmark, path: '/app/bookmarks', shortcut: '⌘6' },
  { id: 'analytics', label: 'Analytics', icon: TrendingUp, path: '/app/analytics', shortcut: '⌘7' },
  { id: 'leaderboard', label: 'Leaderboard', icon: Trophy, path: '/app/leaderboard' },
  { id: 'profile', label: 'Profile', icon: User, path: '/app/profile' },
];

export default function CommandPalette() {
  const { commandPaletteOpen, setCommandPaletteOpen } = useAppStore();
  const [query, setQuery] = useState('');
  const [selectedIndex, setSelectedIndex] = useState(0);
  const inputRef = useRef(null);
  const navigate = useNavigate();

  const filtered = COMMANDS.filter((cmd) =>
    cmd.label.toLowerCase().includes(query.toLowerCase())
  );

  useEffect(() => {
    if (commandPaletteOpen) {
      setQuery('');
      setSelectedIndex(0);
      setTimeout(() => inputRef.current?.focus(), 50);
    }
  }, [commandPaletteOpen]);

  const execute = (cmd) => {
    setCommandPaletteOpen(false);
    navigate(cmd.path);
  };

  const handleKeyDown = (e) => {
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setSelectedIndex((i) => Math.min(i + 1, filtered.length - 1));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setSelectedIndex((i) => Math.max(i - 1, 0));
    } else if (e.key === 'Enter' && filtered[selectedIndex]) {
      execute(filtered[selectedIndex]);
    }
  };

  return (
    <AnimatePresence>
      {commandPaletteOpen && (
        <>
          <motion.div
            className="overlay"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setCommandPaletteOpen(false)}
          />
          <motion.div
            className="command-palette"
            initial={{ opacity: 0, y: -20, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -20, scale: 0.95 }}
            transition={{ duration: 0.2 }}
          >
            <div className="glass-panel overflow-hidden">
              <div className="flex items-center gap-3 px-4 py-3 border-b border-[var(--border-color)]">
                <Search size={18} className="text-[var(--text-muted)]" />
                <input
                  ref={inputRef}
                  value={query}
                  onChange={(e) => { setQuery(e.target.value); setSelectedIndex(0); }}
                  onKeyDown={handleKeyDown}
                  placeholder="Type a command or search..."
                  className="flex-1 bg-transparent text-sm text-[var(--text-primary)] outline-none placeholder:text-[var(--text-muted)]"
                />
                <kbd className="text-xs text-[var(--text-muted)] bg-[var(--border-subtle)] px-1.5 py-0.5 rounded">ESC</kbd>
              </div>
              <div className="max-h-72 overflow-y-auto py-2">
                {filtered.length === 0 ? (
                  <p className="px-4 py-6 text-sm text-[var(--text-muted)] text-center">No commands found</p>
                ) : (
                  filtered.map((cmd, i) => (
                    <button
                      key={cmd.id}
                      onClick={() => execute(cmd)}
                      onMouseEnter={() => setSelectedIndex(i)}
                      className={`w-full flex items-center gap-3 px-4 py-2.5 text-sm transition-colors ${
                        i === selectedIndex
                          ? 'bg-[var(--color-primary)]/10 text-[var(--color-primary)]'
                          : 'text-[var(--text-secondary)] hover:bg-[var(--border-subtle)]'
                      }`}
                    >
                      <cmd.icon size={16} />
                      <span className="flex-1 text-left">{cmd.label}</span>
                      {cmd.shortcut && (
                        <kbd className="text-xs text-[var(--text-muted)]">{cmd.shortcut}</kbd>
                      )}
                    </button>
                  ))
                )}
              </div>
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
}
