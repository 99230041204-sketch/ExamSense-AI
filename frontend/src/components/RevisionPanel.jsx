import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { RotateCcw, CheckCircle } from 'lucide-react';
import { getRevisions, completeRevision } from '../api';
import useAppStore from '../stores/useAppStore';
import useNotificationStore from '../stores/useNotificationStore';
import GlassCard from './ui/GlassCard';
import Badge from './ui/Badge';
import SkeletonLoader from './ui/SkeletonLoader';
import EmptyState from './ui/EmptyState';

const IMPORTANCE_VARIANT = {
  Critical: 'critical', High: 'high', Medium: 'medium', Low: 'low',
};

export default function RevisionPanel() {
  const { userId, addXP, incrementDailyProgress } = useAppStore();
  const { showToast } = useNotificationStore();
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [completing, setCompleting] = useState(null);

  useEffect(() => { loadRevisions(); }, []);

  const loadRevisions = async () => {
    setLoading(true);
    try {
      const response = await getRevisions(userId);
      setTasks(response.data.tasks || []);
    } catch (err) {
      console.error('Failed to load revisions', err);
    } finally {
      setLoading(false);
    }
  };

  const handleComplete = async (articleId, revisionNumber) => {
    const key = `${articleId}-${revisionNumber}`;
    setCompleting(key);
    try {
      await completeRevision({ user_id: userId, article_id: articleId, revision_number: revisionNumber });
      setTasks((prev) => prev.filter((t) => !(t.article_id === articleId && t.revision_number === revisionNumber)));
      addXP(30);
      incrementDailyProgress();
      showToast('Revision complete! +30 XP');
    } catch {
      showToast('Failed to complete revision', 'error');
    } finally {
      setCompleting(null);
    }
  };

  if (loading) return <SkeletonLoader count={3} />;

  return (
    <GlassCard padding="p-6" animate={false}>
      <div className="flex justify-between items-center mb-5">
        <h2 className="font-semibold text-lg text-[var(--text-primary)] flex items-center gap-2">
          <RotateCcw size={20} /> Today's Revisions
        </h2>
        <Badge variant="info">{tasks.length} due</Badge>
      </div>

      {tasks.length === 0 ? (
        <EmptyState
          icon={CheckCircle}
          title="All caught up!"
          description="Nothing to revise today. Great job staying on top of things!"
        />
      ) : (
        <div className="space-y-2">
          <AnimatePresence>
            {tasks.map((task) => {
              const key = `${task.article_id}-${task.revision_number}`;
              return (
                <motion.div
                  key={key}
                  layout
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, x: -20, height: 0 }}
                  className="flex items-center justify-between p-4 rounded-lg border border-[var(--border-color)] hover:bg-[var(--border-subtle)] transition-colors"
                >
                  <div className="flex-1 pr-3 min-w-0">
                    <p className="text-sm font-medium text-[var(--text-primary)] truncate">{task.title}</p>
                    <div className="flex items-center gap-2 mt-1.5">
                      <Badge variant={IMPORTANCE_VARIANT[task.importance_level] || 'low'} size="sm">
                        {task.importance_level}
                      </Badge>
                      <span className="text-xs text-[var(--text-muted)]">Revision #{task.revision_number}</span>
                    </div>
                  </div>
                  <button
                    onClick={() => handleComplete(task.article_id, task.revision_number)}
                    disabled={completing === key}
                    className="btn btn-primary text-xs py-1.5 px-3 shrink-0"
                  >
                    <CheckCircle size={14} />
                    {completing === key ? '...' : 'Done'}
                  </button>
                </motion.div>
              );
            })}
          </AnimatePresence>
        </div>
      )}
    </GlassCard>
  );
}
