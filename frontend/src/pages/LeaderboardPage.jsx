import { useMemo } from 'react';
import { motion } from 'framer-motion';
import { Trophy, Medal, Crown } from 'lucide-react';
import useAppStore from '../stores/useAppStore';
import GlassCard from '../components/ui/GlassCard';
import Avatar from '../components/ui/Avatar';
import Badge from '../components/ui/Badge';

const MOCK_USERS = [
  { name: 'Priya Sharma', xp: 2450, streak: 21 },
  { name: 'Rahul Verma', xp: 1980, streak: 14 },
  { name: 'Ananya Patel', xp: 1720, streak: 9 },
  { name: 'Vikram Singh', xp: 1340, streak: 7 },
  { name: 'Sneha Reddy', xp: 1100, streak: 5 },
  { name: 'Arjun Mehta', xp: 890, streak: 3 },
];

const RANK_ICONS = [Crown, Medal, Medal];

export default function LeaderboardPage() {
  const { userName, xp, streak, level } = useAppStore();

  const leaderboard = useMemo(() => {
    const all = [...MOCK_USERS, { name: userName, xp, streak, isCurrentUser: true }];
    return all.sort((a, b) => b.xp - a.xp).map((u, i) => ({ ...u, rank: i + 1 }));
  }, [userName, xp, streak]);

  const currentUserRank = leaderboard.find((u) => u.isCurrentUser)?.rank;

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <GlassCard className="text-center py-6">
        <Trophy size={32} className="mx-auto mb-2 text-amber-500" />
        <h2 className="text-xl font-bold text-[var(--text-primary)]">Leaderboard</h2>
        <p className="text-sm text-[var(--text-muted)]">Compete with fellow aspirants</p>
        {currentUserRank && (
          <div className="mt-4 inline-flex items-center gap-2 px-4 py-2 rounded-full bg-[var(--color-primary)]/10 text-[var(--color-primary)] text-sm font-semibold">
            Your rank: #{currentUserRank} · Level {level} · {xp} XP
          </div>
        )}
      </GlassCard>

      <div className="space-y-2">
        {leaderboard.map((user, i) => {
          const RankIcon = RANK_ICONS[user.rank - 1];
          return (
            <motion.div
              key={user.name}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.05 }}
            >
              <GlassCard
                className={`flex items-center gap-4 !p-4 ${
                  user.isCurrentUser ? 'ring-2 ring-[var(--color-primary)]/30' : ''
                }`}
                animate={false}
              >
                <div className="w-8 text-center font-bold text-[var(--text-muted)]">
                  {RankIcon ? <RankIcon size={20} className={`mx-auto ${user.rank === 1 ? 'text-amber-500' : 'text-[var(--text-muted)]'}`} /> : `#${user.rank}`}
                </div>
                <Avatar name={user.name} size="md" />
                <div className="flex-1 min-w-0">
                  <p className="font-semibold text-[var(--text-primary)] truncate">
                    {user.name}
                    {user.isCurrentUser && <Badge size="sm" className="ml-2">You</Badge>}
                  </p>
                  <p className="text-xs text-[var(--text-muted)]">{user.streak} day streak</p>
                </div>
                <div className="text-right">
                  <p className="font-bold text-[var(--color-primary)]">{user.xp.toLocaleString()}</p>
                  <p className="text-[0.625rem] text-[var(--text-muted)]">XP</p>
                </div>
              </GlassCard>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
