import { useEffect } from 'react';
import { motion } from 'framer-motion';
import confetti from 'canvas-confetti';
import { Pie, Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS, ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement,
} from 'chart.js';
import { Trophy, RotateCcw, Clock, Target } from 'lucide-react';
import GlassCard from './ui/GlassCard';
import StatCard from './ui/StatCard';

ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement);

export default function QuizResults({ answerLog, onFinish }) {
  const totalQuestions = answerLog.length;
  const correctCount = answerLog.filter((a) => a.isCorrect).length;
  const incorrectCount = totalQuestions - correctCount;
  const accuracy = totalQuestions > 0 ? Math.round((correctCount / totalQuestions) * 100) : 0;

  const totalTime = answerLog.reduce((sum, a) => sum + a.timeTakenSeconds, 0);
  const avgTime = totalQuestions > 0 ? (totalTime / totalQuestions).toFixed(1) : 0;
  const fastestQuestion = answerLog.reduce((min, a) => (a.timeTakenSeconds < min.timeTakenSeconds ? a : min), answerLog[0]);
  const slowestQuestion = answerLog.reduce((max, a) => (a.timeTakenSeconds > max.timeTakenSeconds ? a : max), answerLog[0]);

  useEffect(() => {
    if (accuracy >= 80) {
      confetti({ particleCount: 60, spread: 50, origin: { y: 0.7 } });
    }
    onFinish?.();
  }, []);

  const pieData = {
    labels: ['Correct', 'Incorrect'],
    datasets: [{ data: [correctCount, incorrectCount], backgroundColor: ['#10b981', '#ef4444'], borderWidth: 0 }],
  };

  const barData = {
    labels: answerLog.map((a) => `Q${a.questionNumber}`),
    datasets: [{
      label: 'Time (s)',
      data: answerLog.map((a) => a.timeTakenSeconds),
      backgroundColor: answerLog.map((a) => (a.isCorrect ? '#10b981' : '#ef4444')),
      borderRadius: 6,
    }],
  };

  const chartOptions = {
    responsive: true,
    plugins: { legend: { display: false } },
    scales: { y: { beginAtZero: true, grid: { color: 'rgba(148,163,184,0.1)' } }, x: { grid: { display: false } } },
  };

  return (
    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
      <GlassCard className="text-center py-8" animate={false}>
        <Trophy size={40} className={`mx-auto mb-3 ${accuracy >= 80 ? 'text-amber-500' : 'text-[var(--color-primary)]'}`} />
        <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-1">Quiz Complete!</h2>
        <p className="text-[var(--text-secondary)]">
          You scored <span className="font-bold text-[var(--color-primary)]">{correctCount}/{totalQuestions}</span> ({accuracy}%)
        </p>
      </GlassCard>

      <div className="grid-stats">
        <StatCard label="Accuracy" value={`${accuracy}%`} icon={Target} color="success" />
        <StatCard label="Avg. Time" value={`${avgTime}s`} icon={Clock} color="primary" />
        <StatCard label="Fastest" value={`Q${fastestQuestion?.questionNumber} (${fastestQuestion?.timeTakenSeconds}s)`} color="accent" />
        <StatCard label="Slowest" value={`Q${slowestQuestion?.questionNumber} (${slowestQuestion?.timeTakenSeconds}s)`} color="warning" />
      </div>

      <div className="grid sm:grid-cols-2 gap-6">
        <GlassCard animate={false}>
          <p className="text-sm font-medium text-[var(--text-secondary)] mb-3 text-center">Correct vs Incorrect</p>
          <div className="max-w-[200px] mx-auto"><Pie data={pieData} /></div>
        </GlassCard>
        <GlassCard animate={false}>
          <p className="text-sm font-medium text-[var(--text-secondary)] mb-3 text-center">Time per Question</p>
          <Bar data={barData} options={chartOptions} />
        </GlassCard>
      </div>

      <GlassCard animate={false}>
        <p className="text-sm font-semibold text-[var(--text-primary)] mb-3">Question Breakdown</p>
        <div className="space-y-2">
          {answerLog.map((a) => (
            <div
              key={a.questionNumber}
              className={`flex items-center justify-between p-3 rounded-lg border text-sm ${
                a.isCorrect
                  ? 'border-emerald-200 bg-emerald-500/5'
                  : 'border-red-200 bg-red-500/5'
              }`}
            >
              <span className="flex-1 pr-3 text-[var(--text-secondary)]">
                Q{a.questionNumber}: {a.question.slice(0, 80)}{a.question.length > 80 ? '...' : ''}
              </span>
              <span className={`whitespace-nowrap font-medium ${a.isCorrect ? 'text-[var(--color-success)]' : 'text-[var(--color-danger)]'}`}>
                {a.isCorrect ? '✓' : '✗'} {a.timeTakenSeconds}s
              </span>
            </div>
          ))}
        </div>
        <button onClick={() => window.location.reload()} className="btn btn-secondary mt-4 w-full">
          <RotateCcw size={16} /> Take Another Quiz
        </button>
      </GlassCard>
    </motion.div>
  );
}
