import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Bookmark, Trash2 } from 'lucide-react';
import { getBookmarks, removeBookmark } from '../api';
import useAppStore from '../stores/useAppStore';
import useNotificationStore from '../stores/useNotificationStore';
import GlassCard from '../components/ui/GlassCard';
import Badge from '../components/ui/Badge';
import SkeletonLoader from '../components/ui/SkeletonLoader';
import EmptyState from '../components/ui/EmptyState';

const IMPORTANCE_VARIANT = {
  Critical: 'critical', High: 'high', Medium: 'medium', Low: 'low',
};

export default function BookmarksPage() {
  const { userId } = useAppStore();
  const { showToast } = useNotificationStore();
  const navigate = useNavigate();
  const [bookmarks, setBookmarks] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { loadBookmarks(); }, []);

  const loadBookmarks = async () => {
    setLoading(true);
    try {
      const res = await getBookmarks(userId);
      setBookmarks(res.data.bookmarks || []);
    } catch {
      showToast('Failed to load bookmarks', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleRemove = async (articleId, e) => {
    e.stopPropagation();
    try {
      await removeBookmark(userId, articleId);
      setBookmarks((prev) => prev.filter((b) => b.id !== articleId));
      showToast('Bookmark removed');
    } catch {
      showToast('Failed to remove bookmark', 'error');
    }
  };

  if (loading) return <SkeletonLoader count={3} />;

  if (bookmarks.length === 0) {
    return (
      <EmptyState
        icon={Bookmark}
        title="No bookmarks yet"
        description="Save articles from your feed to revisit them later."
        action={() => navigate('/app/feed')}
        actionLabel="Browse Feed"
      />
    );
  }

  return (
    <div className="space-y-3">
      <p className="text-sm text-[var(--text-muted)]">{bookmarks.length} saved article{bookmarks.length !== 1 ? 's' : ''}</p>
      {bookmarks.map((b) => (
        <GlassCard
          key={b.id}
          interactive
          onClick={() => navigate(`/app/article/${b.id}`)}
          className="flex items-center justify-between gap-4"
        >
          <div className="flex-1 min-w-0">
            <h3 className="font-semibold text-[var(--text-primary)] truncate">{b.title}</h3>
            <div className="flex items-center gap-2 mt-1">
              <span className="text-xs text-[var(--text-muted)]">{b.source}</span>
              {b.importance_level && (
                <Badge variant={IMPORTANCE_VARIANT[b.importance_level] || 'low'} size="sm">
                  {b.importance_level}
                </Badge>
              )}
            </div>
          </div>
          <button
            onClick={(e) => handleRemove(b.id, e)}
            className="btn btn-ghost p-2 text-[var(--color-danger)] hover:bg-red-500/10 shrink-0"
            aria-label="Remove bookmark"
          >
            <Trash2 size={16} />
          </button>
        </GlassCard>
      ))}
    </div>
  );
}
