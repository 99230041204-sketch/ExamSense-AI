import { motion } from 'framer-motion';

export default function GlassCard({
  children,
  className = '',
  interactive = false,
  onClick,
  padding = 'p-5',
  animate = true,
}) {
  const classes = [
    'glass-card',
    padding,
    interactive ? 'glass-card-interactive cursor-pointer' : '',
    className,
  ].filter(Boolean).join(' ');

  if (animate) {
    return (
      <motion.div
        className={classes}
        onClick={onClick}
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
        whileHover={interactive ? { y: -2 } : undefined}
      >
        {children}
      </motion.div>
    );
  }

  return (
    <div className={classes} onClick={onClick}>
      {children}
    </div>
  );
}
