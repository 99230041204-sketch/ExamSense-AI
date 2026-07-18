import { Flame } from 'lucide-react';
import { motion } from 'framer-motion';
import useAppStore from '../../stores/useAppStore';

export default function StreakCounter({ compact = false }) {
  const { streak } = useAppStore();

  if (compact) {
    return (
      <div className="flex items-center gap-2 text-sm">
        <motion.div
          animate={streak > 0 ? { scale: [1, 1.15, 1] } : {}}
          transition={{ repeat: Infinity, duration: 2 }}
        >
          <Flame size={16} className={streak > 0 ? 'text-orange-500' : 'text-[var(--text-muted)]'} />
        </motion.div>
        <span className="text-[var(--text-secondary)]">
          <span className="font-bold text-[var(--text-primary)]">{streak}</span> day streak
        </span>
      </div>
    );
  }

  return (
    <div className="glass-card p-4 flex items-center gap-4">
      <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${streak > 0 ? 'bg-orange-500/10' : 'bg-[var(--border-subtle)]'}`}>
        <Flame size={24} className={streak > 0 ? 'text-orange-500' : 'text-[var(--text-muted)]'} />
      </div>
      <div>
        <p className="text-2xl font-bold text-[var(--text-primary)]">{streak}</p>
        <p className="text-xs text-[var(--text-muted)]">Day Streak</p>
      </div>
    </div>
  );
}
