const VARIANTS = {
  critical: 'bg-red-500/10 text-red-600 border-red-200',
  high: 'bg-orange-500/10 text-orange-600 border-orange-200',
  medium: 'bg-yellow-500/10 text-yellow-700 border-yellow-200',
  low: 'bg-gray-500/10 text-gray-600 border-gray-200',
  default: 'bg-[var(--color-primary)]/10 text-[var(--color-primary)] border-[var(--color-primary)]/20',
  success: 'bg-emerald-500/10 text-emerald-600 border-emerald-200',
  info: 'bg-cyan-500/10 text-cyan-600 border-cyan-200',
};

const SIZE_CLASSES = {
  sm: 'text-[0.625rem] px-1.5 py-0.5',
  md: 'text-xs px-2 py-0.5',
  lg: 'text-sm px-3 py-1',
};

export default function Badge({
  children,
  variant = 'default',
  size = 'md',
  dot = false,
  className = '',
}) {
  const variantClass = VARIANTS[variant.toLowerCase()] || VARIANTS[variant] || VARIANTS.default;

  return (
    <span
      className={`inline-flex items-center gap-1 font-medium rounded-full border ${variantClass} ${SIZE_CLASSES[size]} ${className}`}
    >
      {dot && <span className="w-1.5 h-1.5 rounded-full bg-current" />}
      {children}
    </span>
  );
}
