import { useState, useEffect } from 'react';
import { Save, User } from 'lucide-react';
import { getProfile, updateProfile } from '../api';
import useAppStore from '../stores/useAppStore';
import useNotificationStore from '../stores/useNotificationStore';
import GlassCard from '../components/ui/GlassCard';
import Avatar from '../components/ui/Avatar';
import SkeletonLoader from '../components/ui/SkeletonLoader';
import XPBar from '../components/gamification/XPBar';
import StreakCounter from '../components/gamification/StreakCounter';
import DailyGoalRing from '../components/gamification/DailyGoalRing';
import AchievementBadge, { ACHIEVEMENTS } from '../components/gamification/AchievementBadge';

export default function ProfilePage() {
  const { userId, userName, setUserName, achievements } = useAppStore();
  const { showToast } = useNotificationStore();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({ name: '', target_exam: '', weak_subjects: '', strong_subjects: '' });

  useEffect(() => { loadProfile(); }, []);

  const loadProfile = async () => {
    setLoading(true);
    try {
      const res = await getProfile(userId);
      const p = res.data;
      setForm({
        name: p.name || userName,
        target_exam: p.target_exam || '',
        weak_subjects: (p.weak_subjects || []).join(', '),
        strong_subjects: (p.strong_subjects || []).join(', '),
      });
    } catch {
      setForm({ name: userName, target_exam: '', weak_subjects: '', strong_subjects: '' });
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      const payload = {
        weak_subjects: form.weak_subjects.split(',').map((s) => s.trim()).filter(Boolean),
        strong_subjects: form.strong_subjects.split(',').map((s) => s.trim()).filter(Boolean),
      };
      await updateProfile(userId, payload);
      setUserName(form.name);
      showToast('Profile updated!');
    } catch {
      showToast('Failed to update profile', 'error');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <SkeletonLoader count={2} />;

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <GlassCard className="flex items-center gap-4">
        <Avatar name={form.name} size="xl" />
        <div>
          <h2 className="text-xl font-bold text-[var(--text-primary)]">{form.name}</h2>
          <p className="text-sm text-[var(--text-muted)]">{form.target_exam || 'No exam set'}</p>
        </div>
        <div className="ml-auto">
          <DailyGoalRing size={56} />
        </div>
      </GlassCard>

      <div className="grid sm:grid-cols-2 gap-4">
        <XPBar />
        <StreakCounter />
      </div>

      <GlassCard>
        <h3 className="font-semibold text-[var(--text-primary)] mb-4 flex items-center gap-2">
          <User size={18} /> Edit Profile
        </h3>
        <div className="space-y-4">
          <div>
            <label className="text-xs font-medium text-[var(--text-muted)] uppercase">Name</label>
            <input className="input mt-1" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          </div>
          <div>
            <label className="text-xs font-medium text-[var(--text-muted)] uppercase">Target Exam</label>
            <input className="input mt-1" value={form.target_exam} onChange={(e) => setForm({ ...form, target_exam: e.target.value })} />
          </div>
          <div>
            <label className="text-xs font-medium text-[var(--text-muted)] uppercase">Weak Subjects (comma-separated)</label>
            <input className="input mt-1" value={form.weak_subjects} onChange={(e) => setForm({ ...form, weak_subjects: e.target.value })} />
          </div>
          <div>
            <label className="text-xs font-medium text-[var(--text-muted)] uppercase">Strong Subjects (comma-separated)</label>
            <input className="input mt-1" value={form.strong_subjects} onChange={(e) => setForm({ ...form, strong_subjects: e.target.value })} />
          </div>
          <button onClick={handleSave} disabled={saving} className="btn btn-primary">
            <Save size={16} /> {saving ? 'Saving...' : 'Save Changes'}
          </button>
        </div>
      </GlassCard>

      <GlassCard>
        <h3 className="font-semibold text-[var(--text-primary)] mb-4">Achievements</h3>
        <div className="flex flex-wrap gap-3">
          {Object.keys(ACHIEVEMENTS).map((id) => (
            <div key={id} className="flex flex-col items-center gap-1">
              <AchievementBadge id={id} unlocked={achievements.includes(id)} />
              <span className="text-[0.625rem] text-[var(--text-muted)]">{ACHIEVEMENTS[id].label}</span>
            </div>
          ))}
        </div>
      </GlassCard>
    </div>
  );
}
