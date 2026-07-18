import { motion } from 'framer-motion';

export default function EmptyState({
  icon: Icon,
  title = 'Nothing here yet',
  description = '',
  action,
  actionLabel,
}) {
  return (
    <motion.div
      className="flex flex-col items-center justify-center py-16 px-6 text-center"
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.4 }}
    >
      {Icon && (
        <div className="w-16 h-16 rounded-2xl bg-[var(--border-subtle)] flex items-center justify-center mb-4">
          <Icon size={28} className="text-[var(--text-muted)]" />
        </div>
      )}
      <h3 className="text-lg font-semibold text-[var(--text-primary)] mb-1">{title}</h3>
      {description && (
        <p className="text-sm text-[var(--text-secondary)] max-w-sm mb-6">{description}</p>
      )}
      {action && actionLabel && (
        <button onClick={action} className="btn btn-primary">
          {actionLabel}
        </button>
      )}
    </motion.div>
  );
}
