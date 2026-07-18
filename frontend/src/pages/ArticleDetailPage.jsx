import { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { ExternalLink, Bookmark, CheckCircle, ArrowLeft } from 'lucide-react';
import { getArticle, markArticleRead, addBookmark } from '../api';
import useAppStore from '../stores/useAppStore';
import useNotificationStore from '../stores/useNotificationStore';
import GlassCard from '../components/ui/GlassCard';
import Badge from '../components/ui/Badge';
import SkeletonLoader from '../components/ui/SkeletonLoader';
import EmptyState from '../components/ui/EmptyState';

const IMPORTANCE_VARIANT = {
  Critical: 'critical',
  High: 'high',
  Medium: 'medium',
  Low: 'low',
};

export default function ArticleDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { userId, incrementDailyProgress, addXP, unlockAchievement } = useAppStore();
  const { showToast } = useNotificationStore();
  const [article, setArticle] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadArticle();
  }, [id]);

  const loadArticle = async () => {
    setLoading(true);
    try {
      const res = await getArticle(id);
      if (res.data.error) {
        setError(res.data.error);
      } else {
        setArticle(res.data);
      }
    } catch {
      setError('Failed to load article');
    } finally {
      setLoading(false);
    }
  };

  const handleMarkRead = async () => {
    try {
      await markArticleRead(userId, Number(id));
      incrementDailyProgress();
      addXP(25);
      unlockAchievement('reader_10');
      showToast('Article marked as read! +25 XP');
      navigate('/app/feed');
    } catch {
      showToast('Failed to mark as read', 'error');
    }
  };

  const handleBookmark = async () => {
    try {
      await addBookmark(userId, Number(id));
      showToast('Article bookmarked!');
    } catch {
      showToast('Failed to bookmark', 'error');
    }
  };

  if (loading) return <SkeletonLoader count={1} />;
  if (error || !article) {
    return (
      <EmptyState
        title="Article not found"
        description={error || 'This article may have been removed.'}
        action={() => navigate('/app/feed')}
        actionLabel="Back to Feed"
      />
    );
  }

  return (
    <div className="max-w-3xl mx-auto space-y-4">
      <Link to="/app/feed" className="inline-flex items-center gap-1 text-sm text-[var(--text-muted)] hover:text-[var(--text-primary)]">
        <ArrowLeft size={16} /> Back to Feed
      </Link>

      <GlassCard padding="p-6">
        <div className="flex items-start justify-between gap-3 mb-4">
          <h1 className="text-2xl font-bold text-[var(--text-primary)]">{article.title}</h1>
          <Badge variant={IMPORTANCE_VARIANT[article.importance_level] || 'low'}>
            {article.importance_level}
          </Badge>
        </div>

        <div className="flex flex-wrap items-center gap-3 text-sm text-[var(--text-muted)] mb-4">
          <span>{article.source}</span>
          {article.published_date && <span>{article.published_date}</span>}
          {article.url && (
            <a href={article.url} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1 text-[var(--color-primary)] hover:underline">
              Source <ExternalLink size={14} />
            </a>
          )}
        </div>

        <div className="flex flex-wrap gap-1.5 mb-6">
          {(article.subjects || []).map((s) => (
            <Badge key={s} variant="info" size="sm">{s}</Badge>
          ))}
        </div>

        {article.body ? (
          <div className="prose prose-sm max-w-none text-[var(--text-secondary)] whitespace-pre-wrap leading-relaxed">
            {article.body}
          </div>
        ) : (
          <p className="text-[var(--text-muted)] italic">Full article content is being processed.</p>
        )}

        {article.explainability && (
          <div className="mt-6 p-4 rounded-lg bg-[var(--color-primary)]/5 border border-[var(--color-primary)]/10">
            <p className="text-xs font-semibold text-[var(--color-primary)] uppercase mb-1">Why this matters</p>
            <p className="text-sm text-[var(--text-secondary)]">{article.explainability}</p>
          </div>
        )}

        <div className="flex gap-3 mt-6 pt-4 border-t border-[var(--border-color)]">
          <button onClick={handleMarkRead} className="btn btn-primary">
            <CheckCircle size={16} /> Mark as Read
          </button>
          <button onClick={handleBookmark} className="btn btn-secondary">
            <Bookmark size={16} /> Bookmark
          </button>
        </div>
      </GlassCard>
    </div>
  );
}
