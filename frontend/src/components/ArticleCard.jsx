import { useNavigate } from 'react-router-dom';
import { Bookmark, CheckCircle, ExternalLink, Target } from 'lucide-react';
import GlassCard from './ui/GlassCard';
import Badge from './ui/Badge';

const IMPORTANCE_VARIANT = {
  Critical: 'critical',
  High: 'high',
  Medium: 'medium',
  Low: 'low',
};

export default function ArticleCard({ article, onMarkRead, onBookmark, onOpen }) {
  const navigate = useNavigate();
  const variant = IMPORTANCE_VARIANT[article.importance_level] || 'low';

  const handleOpen = () => {
    if (onOpen) onOpen(article.id);
    else navigate(`/app/article/${article.id}`);
  };

  return (
    <GlassCard interactive onClick={handleOpen} className="group">
      <div className="flex items-start justify-between gap-3">
        <h3 className="font-semibold text-[var(--text-primary)] flex-1 leading-snug group-hover:text-[var(--color-primary)] transition-colors">
          {article.title}
        </h3>
        <Badge variant={variant}>{article.importance_level}</Badge>
      </div>

      <div className="flex items-center gap-3 mt-2 text-sm text-[var(--text-muted)]">
        <span>{article.source}</span>
        {article.relevance_score != null && (
          <span className="flex items-center gap-1">
            <Target size={12} /> Score: {article.relevance_score}
          </span>
        )}
        {article.matched_weak_subject && (
          <Badge variant="default" size="sm" dot>Weak subject match</Badge>
        )}
      </div>

      <div className="flex flex-wrap gap-1.5 mt-3">
        {(article.subjects || []).map((subject) => (
          <Badge key={subject} variant="info" size="sm">{subject}</Badge>
        ))}
      </div>

      <div className="flex items-center gap-2 mt-4 pt-3 border-t border-[var(--border-color)]" onClick={(e) => e.stopPropagation()}>
        <button
          onClick={() => onMarkRead(article.id)}
          className="btn btn-ghost text-xs py-1.5 px-2.5 text-[var(--color-success)] hover:bg-emerald-500/10"
        >
          <CheckCircle size={14} /> Mark read
        </button>
        <button
          onClick={() => onBookmark(article.id)}
          className="btn btn-ghost text-xs py-1.5 px-2.5 hover:bg-amber-500/10 hover:text-amber-600"
        >
          <Bookmark size={14} /> Save
        </button>
        <button
          onClick={handleOpen}
          className="btn btn-ghost text-xs py-1.5 px-2.5 ml-auto"
        >
          <ExternalLink size={14} /> Read
        </button>
      </div>
    </GlassCard>
  );
}
