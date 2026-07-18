const SIZES = { sm: 'w-8 h-8 text-xs', md: 'w-10 h-10 text-sm', lg: 'w-14 h-14 text-lg', xl: 'w-20 h-20 text-2xl' };

const COLORS = [
  'bg-indigo-500', 'bg-violet-500', 'bg-cyan-500', 'bg-emerald-500',
  'bg-amber-500', 'bg-rose-500', 'bg-blue-500', 'bg-teal-500',
];

function getInitials(name) {
  if (!name) return '?';
  return name.split(' ').map((w) => w[0]).join('').toUpperCase().slice(0, 2);
}

function getColor(name) {
  let hash = 0;
  for (let i = 0; i < (name || '').length; i++) hash = name.charCodeAt(i) + ((hash << 5) - hash);
  return COLORS[Math.abs(hash) % COLORS.length];
}

export default function Avatar({ name, src, size = 'md', className = '', online }) {
  const sizeClass = SIZES[size] || SIZES.md;

  return (
    <div className={`relative inline-flex ${className}`}>
      {src ? (
        <img
          src={src}
          alt={name || 'Avatar'}
          className={`${sizeClass} rounded-full object-cover ring-2 ring-[var(--border-color)]`}
        />
      ) : (
        <div
          className={`${sizeClass} ${getColor(name)} rounded-full flex items-center justify-center font-semibold text-white ring-2 ring-[var(--border-color)]`}
        >
          {getInitials(name)}
        </div>
      )}
      {online !== undefined && (
        <span
          className={`absolute bottom-0 right-0 w-3 h-3 rounded-full border-2 border-[var(--bg-surface)] ${
            online ? 'bg-[var(--color-success)]' : 'bg-[var(--text-muted)]'
          }`}
        />
      )}
    </div>
  );
}
