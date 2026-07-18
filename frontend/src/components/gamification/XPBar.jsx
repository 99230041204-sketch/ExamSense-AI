import { motion } from 'framer-motion';
import { Zap } from 'lucide-react';
import useAppStore from '../../stores/useAppStore';

export default function XPBar({ compact = false, showLevel = true }) {
  const { xp, level } = useAppStore();
  const xpInLevel = xp % 500;
  const percent = (xpInLevel / 500) * 100;

  if (compact) {
    return (
      <div className="space-y-1">
        {showLevel && (
          <div className="flex items-center justify-between text-xs">
            <span className="flex items-center gap-1 text-[var(--text-muted)]">
              <Zap size={12} className="text-[var(--color-primary)]" />
              Level {level}
            </span>
            <span className="text-[var(--text-muted)]">{xpInLevel}/500 XP</span>
          </div>
        )}
        <div className="w-full h-1.5 bg-[var(--border-subtle)] rounded-full overflow-hidden">
          <motion.div
            className="h-full gradient-bg rounded-full"
            initial={{ width: 0 }}
            animate={{ width: `${percent}%` }}
            transition={{ duration: 0.5 }}
          />
        </div>
      </div>
    );
  }

  return (
    <div className="glass-card p-4">
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg gradient-bg flex items-center justify-center">
            <Zap size={16} className="text-white" />
          </div>
          <div>
            <p className="text-sm font-semibold text-[var(--text-primary)]">Level {level}</p>
            <p className="text-xs text-[var(--text-muted)]">{xp} total XP</p>
          </div>
        </div>
        <span className="text-xs text-[var(--text-muted)]">{xpInLevel}/500</span>
      </div>
      <div className="w-full h-2.5 bg-[var(--border-subtle)] rounded-full overflow-hidden">
        <motion.div
          className="h-full gradient-bg rounded-full"
          initial={{ width: 0 }}
          animate={{ width: `${percent}%` }}
          transition={{ duration: 0.6 }}
        />
      </div>
    </div>
  );
}
