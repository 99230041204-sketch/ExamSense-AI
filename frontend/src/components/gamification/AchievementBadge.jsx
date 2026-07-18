import { motion } from 'framer-motion';
import { Lock } from 'lucide-react';
import Tooltip from '../ui/Tooltip';

const ACHIEVEMENTS = {
  first_quiz: { label: 'First Quiz', icon: '🎯', description: 'Complete your first quiz' },
  streak_7: { label: 'Week Warrior', icon: '🔥', description: '7-day study streak' },
  streak_30: { label: 'Monthly Master', icon: '⭐', description: '30-day study streak' },
  daily_goal: { label: 'Goal Crusher', icon: '💪', description: 'Hit your daily goal' },
  reader_10: { label: 'Avid Reader', icon: '📚', description: 'Read 10 articles' },
  quiz_perfect: { label: 'Perfect Score', icon: '🏆', description: 'Score 100% on a quiz' },
};

export default function AchievementBadge({ id, unlocked = false, size = 'md' }) {
  const achievement = ACHIEVEMENTS[id] || { label: id, icon: '🏅', description: '' };
  const sizeClass = size === 'sm' ? 'w-10 h-10 text-lg' : 'w-14 h-14 text-2xl';

  return (
    <Tooltip content={unlocked ? achievement.description : 'Locked'}>
      <motion.div
        className={`${sizeClass} rounded-xl flex items-center justify-center border-2 transition-colors ${
          unlocked
            ? 'border-[var(--color-primary)]/30 bg-[var(--color-primary)]/10'
            : 'border-[var(--border-color)] bg-[var(--border-subtle)] opacity-50'
        }`}
        whileHover={{ scale: 1.05 }}
      >
        {unlocked ? (
          <span>{achievement.icon}</span>
        ) : (
          <Lock size={size === 'sm' ? 14 : 18} className="text-[var(--text-muted)]" />
        )}
      </motion.div>
    </Tooltip>
  );
}

export { ACHIEVEMENTS };
