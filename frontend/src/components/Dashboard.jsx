import { useState, useEffect } from 'react';
import { BookOpen, Target, Brain, RotateCcw, AlertTriangle, CheckCircle } from 'lucide-react';
import { getDashboard } from '../api';
import useAppStore from '../stores/useAppStore';
import StatCard from './ui/StatCard';
import ProgressBar from './ui/ProgressBar';
import GlassCard from './ui/GlassCard';
import SkeletonLoader from './ui/SkeletonLoader';
import XPBar from './gamification/XPBar';
import StreakCounter from './gamification/StreakCounter';
import DailyGoalRing from './gamification/DailyGoalRing';

export default function Dashboard() {
  const { userId } = useAppStore();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { loadStats(); }, []);

  const loadStats = async () => {
    try {
      const response = await getDashboard(userId);
      setStats(response.data);
    } catch (err) {
      console.error('Failed to load dashboard', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <SkeletonLoader type="stat" count={4} />;
  if (!stats) return <p className="text-[var(--color-danger)]">Failed to load dashboard data.</p>;

  return (
    <div className="space-y-6">
      <div className="grid lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 grid-stats">
          <StatCard label="Target Exam" value={stats.target_exam || '—'} icon={Target} color="primary" />
          <StatCard label="Articles Read" value={stats.articles_read} icon={BookOpen} color="accent" />
          <StatCard label="Quiz Accuracy" value={`${stats.quiz_overall_accuracy}%`} icon={Brain} color="success" />
          <StatCard label="Questions Attempted" value={stats.quiz_total_attempted} icon={Brain} color="warning" />
        </div>
        <div className="flex flex-col items-center justify-center glass-card p-6">
          <DailyGoalRing size={80} />
          <p className="text-sm text-[var(--text-muted)] mt-3">Daily Goal Progress</p>
        </div>
      </div>

      <div className="grid sm:grid-cols-2 gap-4">
        <XPBar />
        <StreakCounter />
      </div>

      <GlassCard animate={false}>
        <div className="flex justify-between items-center mb-3">
          <h3 className="font-semibold text-[var(--text-primary)] flex items-center gap-2">
            <RotateCcw size={18} /> Revision Progress
          </h3>
          <span className="text-sm text-[var(--text-muted)]">
            {stats.completed_revisions} / {stats.total_revisions_scheduled}
          </span>
        </div>
        <ProgressBar
          value={stats.revision_completion_rate}
          max={100}
          color="accent"
          showLabel
        />
      </GlassCard>

      <div className="grid sm:grid-cols-2 gap-4">
        <GlassCard animate={false} className="border-l-4 border-l-red-400">
          <h3 className="font-semibold text-red-600 mb-3 flex items-center gap-2">
            <AlertTriangle size={18} /> Weak Subjects
          </h3>
          {stats.weak_subjects.length === 0 ? (
            <p className="text-sm text-[var(--text-muted)]">None specified — update your profile.</p>
          ) : (
            <ul className="space-y-1.5">
              {stats.weak_subjects.map((s) => (
                <li key={s} className="text-sm text-[var(--text-secondary)] flex items-center gap-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-red-400" />{s}
                </li>
              ))}
            </ul>
          )}
        </GlassCard>

        <GlassCard animate={false} className="border-l-4 border-l-emerald-400">
          <h3 className="font-semibold text-emerald-600 mb-3 flex items-center gap-2">
            <CheckCircle size={18} /> Strong Subjects
          </h3>
          {stats.strong_subjects.length === 0 ? (
            <p className="text-sm text-[var(--text-muted)]">None specified — update your profile.</p>
          ) : (
            <ul className="space-y-1.5">
              {stats.strong_subjects.map((s) => (
                <li key={s} className="text-sm text-[var(--text-secondary)] flex items-center gap-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />{s}
                </li>
              ))}
            </ul>
          )}
        </GlassCard>
      </div>
    </div>
  );
}
