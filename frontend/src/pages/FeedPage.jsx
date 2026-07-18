import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Newspaper } from 'lucide-react';
import { getFeed, markArticleRead, addBookmark } from '../api';
import useAppStore from '../stores/useAppStore';
import useNotificationStore from '../stores/useNotificationStore';
import ArticleCard from '../components/ArticleCard';
import SearchBar from '../components/SearchBar';
import SkeletonLoader from '../components/ui/SkeletonLoader';
import EmptyState from '../components/ui/EmptyState';

export default function FeedPage() {
  const navigate = useNavigate();
  const { userId, incrementDailyProgress, addXP, updateStreak, unlockAchievement } = useAppStore();
  const { showToast } = useNotificationStore();
  const [feed, setFeed] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchResults, setSearchResults] = useState(null);

  useEffect(() => {
    updateStreak();
    loadFeed();
  }, []);

  const loadFeed = async () => {
    setLoading(true);
    try {
      const response = await getFeed(userId);
      setFeed(response.data.feed || []);
      setError(null);
    } catch {
      setError('Failed to load feed. Is the backend running?');
    } finally {
      setLoading(false);
    }
  };

  const handleMarkRead = async (articleId) => {
    try {
      await markArticleRead(userId, articleId);
      setFeed((prev) => prev.filter((a) => a.id !== articleId));
      incrementDailyProgress();
      addXP(25);
      unlockAchievement('reader_10');
      showToast('Article read! +25 XP');
    } catch {
      showToast('Failed to mark as read', 'error');
    }
  };

  const handleBookmark = async (articleId) => {
    try {
      await addBookmark(userId, articleId);
      showToast('Article bookmarked!');
    } catch {
      showToast('Failed to bookmark', 'error');
    }
  };

  const articles = searchResults !== null ? searchResults : feed;

  return (
    <div className="space-y-4">
      <SearchBar onResults={setSearchResults} />

      {loading && searchResults === null ? (
        <SkeletonLoader count={3} />
      ) : error && searchResults === null ? (
        <EmptyState
          icon={Newspaper}
          title="Couldn't load feed"
          description={error}
          action={loadFeed}
          actionLabel="Retry"
        />
      ) : articles.length === 0 ? (
        <EmptyState
          icon={Newspaper}
          title={searchResults !== null ? 'No results found' : 'Feed is empty'}
          description={searchResults !== null ? 'Try different search terms or filters.' : 'Check back later for new articles.'}
          action={searchResults !== null ? () => setSearchResults(null) : undefined}
          actionLabel={searchResults !== null ? 'Clear Search' : undefined}
        />
      ) : (
        <>
          {searchResults !== null && (
            <p className="text-sm text-[var(--text-muted)]">{searchResults.length} result{searchResults.length !== 1 ? 's' : ''} found</p>
          )}
          <div className="space-y-3 stagger-children">
            {articles.map((article) => (
              <ArticleCard
                key={article.id}
                article={article}
                onMarkRead={handleMarkRead}
                onBookmark={handleBookmark}
                onOpen={(id) => navigate(`/app/article/${id}`)}
              />
            ))}
          </div>
        </>
      )}
    </div>
  );
}
