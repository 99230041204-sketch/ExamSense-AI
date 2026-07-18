import { Suspense, lazy } from 'react';
import { Routes, Route, Navigate, Outlet, useNavigate } from 'react-router-dom';
import './App.css';
import useAppStore from './stores/useAppStore';
import useKeyboardShortcuts from './hooks/useKeyboardShortcuts';
import ErrorBoundary from './components/ErrorBoundary';
import Sidebar from './components/layout/Sidebar';
import Header from './components/layout/Header';
import MobileNav from './components/layout/MobileNav';
import CommandPalette from './components/ui/CommandPalette';
import SkeletonLoader from './components/ui/SkeletonLoader';

const LandingPage = lazy(() => import('./pages/LandingPage'));
const OnboardingPage = lazy(() => import('./pages/OnboardingPage'));
const FeedPage = lazy(() => import('./pages/FeedPage'));
const ArticleDetailPage = lazy(() => import('./pages/ArticleDetailPage'));
const BookmarksPage = lazy(() => import('./pages/BookmarksPage'));
const ProfilePage = lazy(() => import('./pages/ProfilePage'));
const AnalyticsPage = lazy(() => import('./pages/AnalyticsPage'));
const LeaderboardPage = lazy(() => import('./pages/LeaderboardPage'));
const QuizComponent = lazy(() => import('./components/QuizComponent'));
const Dashboard = lazy(() => import('./components/Dashboard'));
const RevisionPanel = lazy(() => import('./components/RevisionPanel'));
const TutorChat = lazy(() => import('./components/TutorChat'));

function PageLoader() {
  return (
    <div className="py-8">
      <SkeletonLoader count={3} />
    </div>
  );
}

function AppLayout() {
  const navigate = useNavigate();
  const { sidebarCollapsed, userId } = useAppStore();
  useKeyboardShortcuts(navigate);

  return (
    <div className="app-layout">
      <Sidebar />
      <div className={`app-main ${sidebarCollapsed ? 'sidebar-collapsed' : ''}`}>
        <Header />
        <main className="app-content page-enter">
          <ErrorBoundary>
            <Suspense fallback={<PageLoader />}>
              <Outlet context={{ userId }} />
            </Suspense>
          </ErrorBoundary>
        </main>
      </div>
      <MobileNav />
      <CommandPalette />
    </div>
  );
}

function App() {
  return (
    <Suspense fallback={<PageLoader />}>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/onboarding" element={<OnboardingPage />} />
        <Route path="/app" element={<AppLayout />}>
          <Route index element={<Navigate to="feed" replace />} />
          <Route path="feed" element={<FeedPage />} />
          <Route path="article/:id" element={<ArticleDetailPage />} />
          <Route path="quiz" element={<QuizComponent />} />
          <Route path="dashboard" element={<Dashboard />} />
          <Route path="revision" element={<RevisionPanel />} />
          <Route path="tutor" element={<TutorChat />} />
          <Route path="bookmarks" element={<BookmarksPage />} />
          <Route path="analytics" element={<AnalyticsPage />} />
          <Route path="leaderboard" element={<LeaderboardPage />} />
          <Route path="profile" element={<ProfilePage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
}

export default App;
