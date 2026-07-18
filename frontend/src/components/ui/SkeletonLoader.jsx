export function SkeletonLine({ width = '100%', height = '1rem', className = '' }) {
  return (
    <div
      className={`animate-shimmer rounded-md ${className}`}
      style={{ width, height }}
    />
  );
}

export function SkeletonCard({ lines = 3 }) {
  return (
    <div className="glass-card p-5 space-y-3">
      <SkeletonLine width="60%" height="1.25rem" />
      {Array.from({ length: lines }).map((_, i) => (
        <SkeletonLine key={i} width={i === lines - 1 ? '40%' : '100%'} />
      ))}
    </div>
  );
}

export default function SkeletonLoader({ count = 3, type = 'card' }) {
  if (type === 'stat') {
    return (
      <div className="grid-stats">
        {Array.from({ length: count }).map((_, i) => (
          <div key={i} className="glass-card p-4 space-y-2">
            <SkeletonLine width="50%" height="0.75rem" />
            <SkeletonLine width="30%" height="1.5rem" />
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {Array.from({ length: count }).map((_, i) => (
        <SkeletonCard key={i} />
      ))}
    </div>
  );
}
