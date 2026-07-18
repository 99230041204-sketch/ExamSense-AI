import { create } from 'zustand';
import { persist } from 'zustand/middleware';

const useAppStore = create(
  persist(
    (set, get) => ({
      userId: 1,
      userName: 'Student',
      theme: 'light',
      sidebarCollapsed: false,
      onboardingComplete: false,
      commandPaletteOpen: false,

      // Gamification
      xp: 0,
      level: 1,
      streak: 0,
      lastActiveDate: null,
      dailyGoal: 5,
      dailyProgress: 0,
      achievements: [],

      setUserId: (id) => set({ userId: id }),
      setUserName: (name) => set({ userName: name }),
      setTheme: (theme) => {
        document.documentElement.setAttribute('data-theme', theme);
        set({ theme });
      },
      toggleTheme: () => {
        const next = get().theme === 'light' ? 'dark' : 'light';
        document.documentElement.setAttribute('data-theme', next);
        set({ theme: next });
      },
      toggleSidebar: () => set((s) => ({ sidebarCollapsed: !s.sidebarCollapsed })),
      setOnboardingComplete: (val) => set({ onboardingComplete: val }),
      setCommandPaletteOpen: (val) => set({ commandPaletteOpen: val }),

      addXP: (amount) => {
        const newXP = get().xp + amount;
        const newLevel = Math.floor(newXP / 500) + 1;
        set({ xp: newXP, level: newLevel });
        return { xp: newXP, level: newLevel, leveledUp: newLevel > get().level };
      },

      incrementDailyProgress: () => {
        const progress = get().dailyProgress + 1;
        set({ dailyProgress: progress });
        if (progress >= get().dailyGoal) {
          get().addXP(50);
        }
        return progress;
      },

      updateStreak: () => {
        const today = new Date().toDateString();
        const last = get().lastActiveDate;
        if (last === today) return get().streak;

        const yesterday = new Date();
        yesterday.setDate(yesterday.getDate() - 1);
        const wasYesterday = last === yesterday.toDateString();

        const newStreak = wasYesterday || !last ? (get().streak || 0) + 1 : 1;
        set({ streak: newStreak, lastActiveDate: today });
        return newStreak;
      },

      unlockAchievement: (id) => {
        const achievements = get().achievements;
        if (!achievements.includes(id)) {
          set({ achievements: [...achievements, id] });
          get().addXP(100);
          return true;
        }
        return false;
      },

      resetDailyProgress: () => set({ dailyProgress: 0 }),
    }),
    {
      name: 'examsense-app',
      partialize: (state) => ({
        userId: state.userId,
        userName: state.userName,
        theme: state.theme,
        onboardingComplete: state.onboardingComplete,
        xp: state.xp,
        level: state.level,
        streak: state.streak,
        lastActiveDate: state.lastActiveDate,
        dailyGoal: state.dailyGoal,
        dailyProgress: state.dailyProgress,
        achievements: state.achievements,
      }),
      onRehydrateStorage: () => (state) => {
        if (state?.theme) {
          document.documentElement.setAttribute('data-theme', state.theme);
        }
      },
    }
  )
);

export default useAppStore;
