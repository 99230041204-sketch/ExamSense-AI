import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowRight, ArrowLeft, Sparkles } from 'lucide-react';
import useAppStore from '../stores/useAppStore';

const EXAMS = ['UPSC', 'SSC', 'IBPS', 'Railways', 'State PSC', 'Other'];
const SUBJECTS = [
  'Economy and Finance', 'Polity and Governance', 'History and Culture',
  'Geography and Environment', 'Science and Technology', 'International Relations',
];

export default function OnboardingPage() {
  const navigate = useNavigate();
  const { setUserName, setOnboardingComplete, updateStreak } = useAppStore();
  const [step, setStep] = useState(0);
  const [name, setName] = useState('');
  const [exam, setExam] = useState('');
  const [weakSubjects, setWeakSubjects] = useState([]);
  const [dailyGoal, setDailyGoal] = useState(5);

  const toggleSubject = (s) => {
    setWeakSubjects((prev) =>
      prev.includes(s) ? prev.filter((x) => x !== s) : [...prev, s]
    );
  };

  const finish = () => {
    setUserName(name || 'Student');
    setOnboardingComplete(true);
    updateStreak();
    navigate('/app/feed');
  };

  const canNext = step === 0 ? name.trim().length > 0 : step === 1 ? exam.length > 0 : true;

  return (
    <div className="min-h-screen flex items-center justify-center p-6 bg-[var(--bg-base)]">
      <div className="w-full max-w-lg">
        <div className="flex items-center gap-2 mb-8 justify-center">
          <div className="w-10 h-10 rounded-xl gradient-bg flex items-center justify-center">
            <Sparkles size={20} className="text-white" />
          </div>
          <span className="font-bold text-xl">ExamSense AI</span>
        </div>

        <div className="flex gap-2 mb-8 justify-center">
          {[0, 1, 2].map((i) => (
            <div
              key={i}
              className={`h-1.5 rounded-full transition-all ${
                i === step ? 'w-8 bg-[var(--color-primary)]' : i < step ? 'w-4 bg-[var(--color-primary)]/50' : 'w-4 bg-[var(--border-color)]'
              }`}
            />
          ))}
        </div>

        <div className="glass-panel p-8">
          <AnimatePresence mode="wait">
            {step === 0 && (
              <motion.div key="s0" initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}>
                <h2 className="text-2xl font-bold mb-2">Welcome! What's your name?</h2>
                <p className="text-sm text-[var(--text-secondary)] mb-6">We'll personalize your study experience.</p>
                <input
                  className="input"
                  placeholder="Enter your name"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  autoFocus
                />
              </motion.div>
            )}

            {step === 1 && (
              <motion.div key="s1" initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}>
                <h2 className="text-2xl font-bold mb-2">Which exam are you preparing for?</h2>
                <p className="text-sm text-[var(--text-secondary)] mb-6">We'll tailor content to your exam pattern.</p>
                <div className="grid grid-cols-2 gap-2">
                  {EXAMS.map((e) => (
                    <button
                      key={e}
                      onClick={() => setExam(e)}
                      className={`p-3 rounded-lg text-sm font-medium border transition-colors ${
                        exam === e
                          ? 'border-[var(--color-primary)] bg-[var(--color-primary)]/10 text-[var(--color-primary)]'
                          : 'border-[var(--border-color)] hover:bg-[var(--border-subtle)]'
                      }`}
                    >
                      {e}
                    </button>
                  ))}
                </div>
              </motion.div>
            )}

            {step === 2 && (
              <motion.div key="s2" initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}>
                <h2 className="text-2xl font-bold mb-2">Customize your goals</h2>
                <p className="text-sm text-[var(--text-secondary)] mb-4">Select weak subjects (optional) and set a daily article goal.</p>
                <div className="flex flex-wrap gap-2 mb-6">
                  {SUBJECTS.map((s) => (
                    <button
                      key={s}
                      onClick={() => toggleSubject(s)}
                      className={`text-xs px-3 py-1.5 rounded-full border transition-colors ${
                        weakSubjects.includes(s)
                          ? 'border-[var(--color-primary)] bg-[var(--color-primary)]/10 text-[var(--color-primary)]'
                          : 'border-[var(--border-color)] text-[var(--text-secondary)]'
                      }`}
                    >
                      {s}
                    </button>
                  ))}
                </div>
                <label className="text-sm font-medium text-[var(--text-secondary)]">Daily article goal</label>
                <div className="flex items-center gap-4 mt-2">
                  <input
                    type="range"
                    min={1}
                    max={20}
                    value={dailyGoal}
                    onChange={(e) => setDailyGoal(Number(e.target.value))}
                    className="flex-1 accent-[var(--color-primary)]"
                  />
                  <span className="text-lg font-bold text-[var(--color-primary)] w-8 text-center">{dailyGoal}</span>
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          <div className="flex justify-between mt-8">
            {step > 0 ? (
              <button onClick={() => setStep((s) => s - 1)} className="btn btn-ghost">
                <ArrowLeft size={16} /> Back
              </button>
            ) : <div />}
            {step < 2 ? (
              <button onClick={() => setStep((s) => s + 1)} disabled={!canNext} className="btn btn-primary">
                Continue <ArrowRight size={16} />
              </button>
            ) : (
              <button onClick={finish} className="btn btn-primary">
                Start Learning <ArrowRight size={16} />
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
