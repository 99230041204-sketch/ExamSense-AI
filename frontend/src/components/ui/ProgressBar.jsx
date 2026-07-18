import { motion } from 'framer-motion';

const COLOR_MAP = {
  primary: 'bg-[var(--color-primary)]',
  success: 'bg-[var(--color-success)]',
  warning: 'bg-[var(--color-warning)]',
  danger: 'bg-[var(--color-danger)]',
  accent: 'bg-[var(--color-accent)]',
  gradient: 'gradient-bg',
};

export default function ProgressBar({
  value = 0,
  max = 100,
  color = 'primary',
  size = 'md',
  showLabel = false,
  animated = true,
  className = '',
}) {
  const percent = Math.min(100, Math.max(0, (value / max) * 100));
  const heightClass = size === 'sm' ? 'h-1.5' : size === 'lg' ? 'h-4' : 'h-2.5';

  return (
    <div className={className}>
      {showLabel && (
        <div className="flex justify-between text-xs text-[var(--text-muted)] mb-1">
          <span>{value} / {max}</span>
          <span>{Math.round(percent)}%</span>
        </div>
      )}
      <div className={`w-full bg-[var(--border-subtle)] rounded-full overflow-hidden ${heightClass}`}>
        {animated ? (
          <motion.div
            className={`${heightClass} rounded-full ${COLOR_MAP[color]}`}
            initial={{ width: 0 }}
            animate={{ width: `${percent}%` }}
            transition={{ duration: 0.6, ease: 'easeOut' }}
          />
        ) : (
          <div
            className={`${heightClass} rounded-full ${COLOR_MAP[color]}`}
            style={{ width: `${percent}%` }}
          />
        )}
      </div>
    </div>
  );
}
