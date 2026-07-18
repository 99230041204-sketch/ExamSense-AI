import { motion } from 'framer-motion';

export default function StatCard({ label, value, icon: Icon, trend, color = 'primary' }) {
  const colorMap = {
    primary: 'text-[var(--color-primary)]',
    success: 'text-[var(--color-success)]',
    warning: 'text-[var(--color-warning)]',
    danger: 'text-[var(--color-danger)]',
    accent: 'text-[var(--color-accent)]',
  };

  return (
    <motion.div
      className="glass-card p-4"
      whileHover={{ y: -2 }}
      transition={{ duration: 0.2 }}
    >
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs font-medium text-[var(--text-muted)] uppercase tracking-wide mb-1">
            {label}
          </p>
          <p className={`text-2xl font-bold ${colorMap[color] || colorMap.primary}`}>
            {value}
          </p>
          {trend && (
            <p className={`text-xs mt-1 ${trend > 0 ? 'text-[var(--color-success)]' : 'text-[var(--color-danger)]'}`}>
              {trend > 0 ? '↑' : '↓'} {Math.abs(trend)}%
            </p>
          )}
        </div>
        {Icon && (
          <div className={`p-2 rounded-lg bg-[var(--border-subtle)] ${colorMap[color]}`}>
            <Icon size={20} />
          </div>
        )}
      </div>
    </motion.div>
  );
}
