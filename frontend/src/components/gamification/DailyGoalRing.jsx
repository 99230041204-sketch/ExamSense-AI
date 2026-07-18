import { motion } from 'framer-motion';
import useAppStore from '../../stores/useAppStore';

export default function DailyGoalRing({ size = 48 }) {
  const { dailyProgress, dailyGoal } = useAppStore();
  const percent = Math.min(100, (dailyProgress / dailyGoal) * 100);
  const radius = (size - 6) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (percent / 100) * circumference;
  const complete = dailyProgress >= dailyGoal;

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="var(--border-subtle)"
          strokeWidth={3}
        />
        <motion.circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={complete ? 'var(--color-success)' : 'var(--color-primary)'}
          strokeWidth={3}
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 0.6 }}
        />
      </svg>
      <span className="absolute text-[0.625rem] font-bold text-[var(--text-primary)]">
        {dailyProgress}/{dailyGoal}
      </span>
    </div>
  );
}
