import { useState, useRef, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Send, Bot, Sparkles } from 'lucide-react';
import { chatWithTutor } from '../api';
import useAppStore from '../stores/useAppStore';
import GlassCard from './ui/GlassCard';
import Avatar from './ui/Avatar';

const SUGGESTIONS = [
  'Explain the latest RBI policy changes',
  'What topics should I focus on for UPSC?',
  'Summarize recent international relations news',
];

export default function TutorChat() {
  const { userId } = useAppStore();
  const [messages, setMessages] = useState([
    { role: 'assistant', text: "Hi! I'm your ExamSense AI Tutor. Ask me anything about your exam prep — current affairs, concepts, or study strategies." },
  ]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async (text) => {
    const trimmed = text.trim();
    if (!trimmed || sending) return;

    setMessages((prev) => [...prev, { role: 'user', text: trimmed }]);
    setInput('');
    setSending(true);

    try {
      const response = await chatWithTutor(userId, trimmed);
      setMessages((prev) => [...prev, { role: 'assistant', text: response.data.response }]);
    } catch {
      setMessages((prev) => [...prev, { role: 'assistant', text: "Sorry, I couldn't respond right now. Please try again." }]);
    } finally {
      setSending(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage(input);
    }
  };

  return (
    <GlassCard padding="p-0" animate={false} className="flex flex-col h-[calc(100vh-180px)] min-h-[500px] overflow-hidden">
      <div className="px-5 py-4 border-b border-[var(--border-color)] flex items-center gap-3">
        <div className="w-9 h-9 rounded-xl gradient-bg flex items-center justify-center">
          <Bot size={18} className="text-white" />
        </div>
        <div>
          <h2 className="font-semibold text-[var(--text-primary)]">AI Tutor</h2>
          <p className="text-xs text-[var(--text-muted)]">Powered by ExamSense AI</p>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-5 space-y-4">
        {messages.map((msg, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            className={`flex gap-3 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}
          >
            {msg.role === 'assistant' ? (
              <div className="w-8 h-8 rounded-lg gradient-bg flex items-center justify-center shrink-0">
                <Sparkles size={14} className="text-white" />
              </div>
            ) : (
              <Avatar name="You" size="sm" />
            )}
            <div className={`max-w-[75%] px-4 py-2.5 text-sm whitespace-pre-wrap ${
              msg.role === 'user' ? 'chat-bubble-user' : 'chat-bubble-assistant'
            }`}>
              {msg.text}
            </div>
          </motion.div>
        ))}

        {sending && (
          <div className="flex gap-3">
            <div className="w-8 h-8 rounded-lg gradient-bg flex items-center justify-center shrink-0">
              <Sparkles size={14} className="text-white" />
            </div>
            <div className="chat-bubble-assistant px-4 py-2.5 text-sm">
              <span className="inline-flex gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-[var(--text-muted)] animate-bounce" style={{ animationDelay: '0ms' }} />
                <span className="w-1.5 h-1.5 rounded-full bg-[var(--text-muted)] animate-bounce" style={{ animationDelay: '150ms' }} />
                <span className="w-1.5 h-1.5 rounded-full bg-[var(--text-muted)] animate-bounce" style={{ animationDelay: '300ms' }} />
              </span>
            </div>
          </div>
        )}

        {messages.length === 1 && (
          <div className="flex flex-wrap gap-2 pt-2">
            {SUGGESTIONS.map((s) => (
              <button
                key={s}
                onClick={() => sendMessage(s)}
                className="text-xs px-3 py-1.5 rounded-full border border-[var(--border-color)] text-[var(--text-secondary)] hover:bg-[var(--border-subtle)] hover:text-[var(--text-primary)] transition-colors"
              >
                {s}
              </button>
            ))}
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="p-4 border-t border-[var(--border-color)] flex gap-2">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question..."
          rows={1}
          className="input flex-1 resize-none min-h-[40px] max-h-[120px]"
        />
        <button
          onClick={() => sendMessage(input)}
          disabled={sending || !input.trim()}
          className="btn btn-primary px-4"
        >
          <Send size={16} />
        </button>
      </div>
    </GlassCard>
  );
}
