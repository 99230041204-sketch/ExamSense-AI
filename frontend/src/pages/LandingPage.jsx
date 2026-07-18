import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Brain, Newspaper, RotateCcw, MessageCircle, ArrowRight, Sparkles, Target, Zap } from 'lucide-react';
import useAppStore from '../stores/useAppStore';

const FEATURES = [
  { icon: Newspaper, title: 'Smart News Feed', desc: 'AI-curated articles ranked by exam relevance and your weak subjects.' },
  { icon: Brain, title: 'Adaptive Quizzes', desc: 'Test yourself on current affairs with instant feedback and analytics.' },
  { icon: RotateCcw, title: 'Spaced Revision', desc: 'Never forget important topics with science-backed revision scheduling.' },
  { icon: MessageCircle, title: 'AI Tutor', desc: 'Ask anything about your exam prep and get personalized guidance.' },
];

export default function LandingPage() {
  const { onboardingComplete } = useAppStore();
  const ctaLink = onboardingComplete ? '/app/feed' : '/onboarding';

  return (
    <div className="min-h-screen">
      <nav className="glass-header px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-9 h-9 rounded-xl gradient-bg flex items-center justify-center">
            <Sparkles size={18} className="text-white" />
          </div>
          <span className="font-bold text-lg">ExamSense AI</span>
        </div>
        <Link to={ctaLink} className="btn btn-primary text-sm">
          {onboardingComplete ? 'Open App' : 'Get Started'}
          <ArrowRight size={16} />
        </Link>
      </nav>

      <section className="hero-gradient text-white py-24 px-6 relative">
        <div className="max-w-4xl mx-auto text-center relative z-10">
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}>
            <span className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/10 text-sm font-medium mb-6">
              <Zap size={14} /> AI-Powered Exam Preparation
            </span>
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold mb-6 leading-tight">
              Study Smarter,<br />Score Higher
            </h1>
            <p className="text-lg sm:text-xl text-white/80 max-w-2xl mx-auto mb-8">
              Personalized news analysis, adaptive quizzes, and spaced revision — all tailored to your target exam.
            </p>
            <div className="flex flex-col sm:flex-row gap-3 justify-center">
              <Link to={ctaLink} className="btn bg-white text-[var(--color-primary)] hover:bg-white/90 text-base px-8 py-3">
                Start Learning Free
                <ArrowRight size={18} />
              </Link>
              <a href="#features" className="btn bg-white/10 text-white hover:bg-white/20 text-base px-8 py-3 border border-white/20">
                See Features
              </a>
            </div>
          </motion.div>
        </div>
      </section>

      <section id="features" className="py-20 px-6 max-w-5xl mx-auto">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold mb-3">Everything you need to ace your exam</h2>
          <p className="text-[var(--text-secondary)]">Built for UPSC, SSC, IBPS, and other competitive exams.</p>
        </div>
        <div className="grid sm:grid-cols-2 gap-6 stagger-children">
          {FEATURES.map((f) => (
            <div key={f.title} className="glass-card p-6">
              <div className="w-12 h-12 rounded-xl bg-[var(--color-primary)]/10 flex items-center justify-center mb-4">
                <f.icon size={24} className="text-[var(--color-primary)]" />
              </div>
              <h3 className="font-semibold text-lg mb-2">{f.title}</h3>
              <p className="text-sm text-[var(--text-secondary)]">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="py-16 px-6 bg-[var(--border-subtle)]">
        <div className="max-w-3xl mx-auto text-center">
          <Target size={40} className="mx-auto mb-4 text-[var(--color-primary)]" />
          <h2 className="text-2xl font-bold mb-3">Ready to boost your prep?</h2>
          <p className="text-[var(--text-secondary)] mb-6">Join thousands of aspirants using AI to stay ahead of current affairs.</p>
          <Link to={ctaLink} className="btn btn-primary text-base px-8">
            Get Started Now <ArrowRight size={18} />
          </Link>
        </div>
      </section>

      <footer className="py-8 px-6 text-center text-sm text-[var(--text-muted)] border-t border-[var(--border-color)]">
        © 2026 ExamSense AI. Smart exam preparation.
      </footer>
    </div>
  );
}
