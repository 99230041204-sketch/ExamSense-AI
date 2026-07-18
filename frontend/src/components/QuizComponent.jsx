import { useState, useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import confetti from 'canvas-confetti';
import { Brain, ArrowRight, CheckCircle, XCircle } from 'lucide-react';
import { getQuiz, submitQuizAnswer } from '../api';
import useAppStore from '../stores/useAppStore';
import QuizResults from './QuizResults';
import GlassCard from './ui/GlassCard';
import ProgressBar from './ui/ProgressBar';
import SkeletonLoader from './ui/SkeletonLoader';
import EmptyState from './ui/EmptyState';

export default function QuizComponent() {
  const { userId, addXP, unlockAchievement, incrementDailyProgress } = useAppStore();
  const [questions, setQuestions] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [selectedOption, setSelectedOption] = useState(null);
  const [feedback, setFeedback] = useState(null);
  const [loading, setLoading] = useState(true);
  const [answerLog, setAnswerLog] = useState([]);
  const questionStartTime = useRef(null);

  useEffect(() => { loadQuiz(); }, []);

  useEffect(() => {
    if (questions.length > 0 && currentIndex < questions.length) {
      questionStartTime.current = Date.now();
    }
  }, [currentIndex, questions]);

  const loadQuiz = async () => {
    setLoading(true);
    try {
      const response = await getQuiz(userId);
      setQuestions(response.data.questions || []);
    } catch (err) {
      console.error('Failed to load quiz', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async () => {
    if (!selectedOption) return;
    const currentQuestion = questions[currentIndex];
    const isCorrect = selectedOption === currentQuestion.correct_option;
    const timeTakenSeconds = Math.round((Date.now() - questionStartTime.current) / 1000);

    try {
      await submitQuizAnswer({
        user_id: userId,
        article_id: currentQuestion.article_id,
        question_text: currentQuestion.question,
        selected_option: selectedOption,
        correct_option: currentQuestion.correct_option,
        time_taken: timeTakenSeconds,
      });
    } catch (err) {
      console.error('Failed to submit answer', err);
    }

    if (isCorrect) addXP(15);

    setAnswerLog((prev) => [
      ...prev,
      {
        questionNumber: currentIndex + 1,
        question: currentQuestion.question,
        selectedOption,
        correctOption: currentQuestion.correct_option,
        isCorrect,
        timeTakenSeconds,
      },
    ]);
    setFeedback(isCorrect ? 'correct' : 'incorrect');
  };

  const handleNext = () => {
    setSelectedOption(null);
    setFeedback(null);
    setCurrentIndex((prev) => prev + 1);
  };

  const handleFinish = () => {
    const correct = answerLog.filter((a) => a.isCorrect).length;
    const total = answerLog.length;
    addXP(total * 10);
    incrementDailyProgress();
    unlockAchievement('first_quiz');
    if (correct === total && total > 0) {
      unlockAchievement('quiz_perfect');
      confetti({ particleCount: 100, spread: 70, origin: { y: 0.6 } });
    }
  };

  if (loading) return <SkeletonLoader count={1} />;
  if (questions.length === 0) {
    return (
      <EmptyState
        icon={Brain}
        title="No quiz available"
        description="Check back later when more articles have been processed."
      />
    );
  }

  if (currentIndex >= questions.length) {
    return <QuizResults answerLog={answerLog} onFinish={handleFinish} />;
  }

  const question = questions[currentIndex];
  const progress = ((currentIndex) / questions.length) * 100;

  return (
    <GlassCard padding="p-6" animate={false}>
      <div className="mb-6">
        <div className="flex justify-between items-center mb-2">
          <span className="text-sm text-[var(--text-muted)]">
            Question {currentIndex + 1} of {questions.length}
          </span>
          <span className="text-xs font-medium text-[var(--color-primary)]">
            {Math.round(progress)}% complete
          </span>
        </div>
        <ProgressBar value={currentIndex} max={questions.length} color="primary" size="sm" />
      </div>

      <h3 className="font-semibold text-lg text-[var(--text-primary)] mb-5 leading-relaxed">
        {question.question}
      </h3>

      <div className="space-y-2.5">
        {Object.entries(question.options).map(([key, text]) => {
          let optionClass = 'quiz-option';
          if (feedback) {
            if (key === question.correct_option) optionClass += ' correct';
            else if (key === selectedOption) optionClass += ' incorrect';
          } else if (key === selectedOption) {
            optionClass += ' selected';
          }

          return (
            <motion.button
              key={key}
              onClick={() => !feedback && setSelectedOption(key)}
              disabled={!!feedback}
              className={`w-full text-left ${optionClass}`}
              whileTap={!feedback ? { scale: 0.98 } : undefined}
            >
              <span className="font-semibold mr-2 text-[var(--color-primary)]">{key.toUpperCase()})</span>
              {text}
            </motion.button>
          );
        })}
      </div>

      <div className="mt-6 flex items-center gap-3">
        {!feedback ? (
          <button onClick={handleSubmit} disabled={!selectedOption} className="btn btn-primary">
            Submit Answer
          </button>
        ) : (
          <>
            <div className={`flex items-center gap-2 text-sm font-medium ${
              feedback === 'correct' ? 'text-[var(--color-success)]' : 'text-[var(--color-danger)]'
            }`}>
              {feedback === 'correct' ? <CheckCircle size={18} /> : <XCircle size={18} />}
              {feedback === 'correct' ? 'Correct! +15 XP' : 'Incorrect'}
            </div>
            <button onClick={handleNext} className="btn btn-primary ml-auto">
              {currentIndex + 1 >= questions.length ? 'See Results' : 'Next'} <ArrowRight size={16} />
            </button>
          </>
        )}
      </div>
    </GlassCard>
  );
}
