import { useState, useEffect } from 'react';
import { Bar, Line } from 'react-chartjs-2';
import {
  Chart as ChartJS, CategoryScale, LinearScale, BarElement, LineElement, PointElement, Tooltip, Legend, Filler,
} from 'chart.js';
import { TrendingUp, BookOpen, Brain, RotateCcw } from 'lucide-react';
import { getDashboard, getQuizResults } from '../api';
import useAppStore from '../stores/useAppStore';
import StatCard from '../components/ui/StatCard';
import ProgressBar from '../components/ui/ProgressBar';
import GlassCard from '../components/ui/GlassCard';
import SkeletonLoader from '../components/ui/SkeletonLoader';

ChartJS.register(CategoryScale, LinearScale, BarElement, LineElement, PointElement, Tooltip, Legend, Filler);

export default function AnalyticsPage() {
  const { userId, xp, streak, dailyProgress, dailyGoal } = useAppStore();
  const [dashboard, setDashboard] = useState(null);
  const [quizStats, setQuizStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { loadData(); }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [dashRes, quizRes] = await Promise.all([
        getDashboard(userId),
        getQuizResults(userId),
      ]);
      setDashboard(dashRes.data);
      setQuizStats(quizRes.data);
    } catch (err) {
      console.error('Failed to load analytics', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <SkeletonLoader type="stat" count={4} />;

  const accuracyData = {
    labels: ['Correct', 'Incorrect'],
    datasets: [{
      data: [quizStats?.correct || 0, (quizStats?.total_attempted || 0) - (quizStats?.correct || 0)],
      backgroundColor: ['#10b981', '#ef4444'],
      borderRadius: 8,
    }],
  };

  const progressData = {
    labels: ['Articles', 'Revisions', 'Quiz', 'Daily Goal'],
    datasets: [{
      label: 'Progress',
      data: [
        dashboard?.articles_read || 0,
        dashboard?.completed_revisions || 0,
        quizStats?.total_attempted || 0,
        dailyProgress,
      ],
      borderColor: '#4f46e5',
      backgroundColor: 'rgba(79, 70, 229, 0.1)',
      fill: true,
      tension: 0.4,
    }],
  };

  const chartOptions = {
    responsive: true,
    plugins: { legend: { display: false } },
    scales: {
      y: { beginAtZero: true, grid: { color: 'rgba(148,163,184,0.1)' } },
      x: { grid: { display: false } },
    },
  };

  return (
    <div className="space-y-6">
      <div className="grid-stats">
        <StatCard label="Articles Read" value={dashboard?.articles_read || 0} icon={BookOpen} color="primary" />
        <StatCard label="Quiz Accuracy" value={`${quizStats?.accuracy_percent || 0}%`} icon={Brain} color="success" />
        <StatCard label="Revision Rate" value={`${dashboard?.revision_completion_rate || 0}%`} icon={RotateCcw} color="accent" />
        <StatCard label="Total XP" value={xp} icon={TrendingUp} color="warning" />
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <GlassCard>
          <h3 className="font-semibold text-[var(--text-primary)] mb-4">Quiz Performance</h3>
          <Bar data={accuracyData} options={chartOptions} />
          <p className="text-xs text-[var(--text-muted)] mt-3 text-center">
            {quizStats?.total_attempted || 0} questions attempted · {quizStats?.correct || 0} correct
          </p>
        </GlassCard>

        <GlassCard>
          <h3 className="font-semibold text-[var(--text-primary)] mb-4">Activity Overview</h3>
          <Line data={progressData} options={chartOptions} />
        </GlassCard>
      </div>

      <GlassCard>
        <h3 className="font-semibold text-[var(--text-primary)] mb-4">Study Metrics</h3>
        <div className="space-y-4">
          <div>
            <div className="flex justify-between text-sm mb-1">
              <span className="text-[var(--text-secondary)]">Daily Goal</span>
              <span className="text-[var(--text-muted)]">{dailyProgress}/{dailyGoal}</span>
            </div>
            <ProgressBar value={dailyProgress} max={dailyGoal} color="primary" />
          </div>
          <div>
            <div className="flex justify-between text-sm mb-1">
              <span className="text-[var(--text-secondary)]">Revision Completion</span>
              <span className="text-[var(--text-muted)]">{dashboard?.revision_completion_rate || 0}%</span>
            </div>
            <ProgressBar value={dashboard?.revision_completion_rate || 0} max={100} color="accent" />
          </div>
          <div className="flex items-center justify-between pt-2 border-t border-[var(--border-color)]">
            <span className="text-sm text-[var(--text-secondary)]">Current Streak</span>
            <span className="text-lg font-bold text-orange-500">{streak} days</span>
          </div>
        </div>
      </GlassCard>
    </div>
  );
}
