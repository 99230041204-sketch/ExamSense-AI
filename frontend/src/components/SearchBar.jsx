import { useState } from 'react';
import { Search, X, SlidersHorizontal } from 'lucide-react';
import { searchArticles } from '../api';

const SUBJECTS = [
  'Economy and Finance', 'Banking and Monetary Policy', 'Polity and Governance',
  'History and Culture', 'Geography and Environment', 'Science and Technology',
  'Defence and Security', 'Sports', 'Awards and Honours', 'International Relations',
  'Government Schemes', 'Environment and Ecology',
];

export default function SearchBar({ onResults }) {
  const [query, setQuery] = useState('');
  const [subject, setSubject] = useState('');
  const [importance, setImportance] = useState('');
  const [searching, setSearching] = useState(false);
  const [showFilters, setShowFilters] = useState(false);

  const handleSearch = async () => {
    setSearching(true);
    try {
      const params = {};
      if (query) params.q = query;
      if (subject) params.subject = subject;
      if (importance) params.importance = importance;
      const response = await searchArticles(params);
      onResults(response.data.results);
    } catch (err) {
      console.error('Search failed', err);
    } finally {
      setSearching(false);
    }
  };

  const handleClear = () => {
    setQuery('');
    setSubject('');
    setImportance('');
    onResults(null);
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') handleSearch();
  };

  const hasFilters = subject || importance;

  return (
    <div className="glass-card p-4">
      <div className="flex gap-2">
        <div className="relative flex-1">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text-muted)]" />
          <input
            id="global-search"
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Search articles..."
            className="input pl-9"
          />
        </div>
        <button
          onClick={() => setShowFilters(!showFilters)}
          className={`btn btn-secondary px-3 ${hasFilters ? 'ring-2 ring-[var(--color-primary)]/30' : ''}`}
          aria-label="Toggle filters"
        >
          <SlidersHorizontal size={16} />
        </button>
        <button onClick={handleSearch} disabled={searching} className="btn btn-primary">
          {searching ? '...' : 'Search'}
        </button>
        {(query || hasFilters) && (
          <button onClick={handleClear} className="btn btn-ghost px-3" aria-label="Clear search">
            <X size={16} />
          </button>
        )}
      </div>

      {showFilters && (
        <div className="flex flex-wrap gap-2 mt-3 pt-3 border-t border-[var(--border-color)]">
          <select value={subject} onChange={(e) => setSubject(e.target.value)} className="input w-auto text-sm py-1.5">
            <option value="">All subjects</option>
            {SUBJECTS.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
          <select value={importance} onChange={(e) => setImportance(e.target.value)} className="input w-auto text-sm py-1.5">
            <option value="">All importance</option>
            <option value="Critical">Critical</option>
            <option value="High">High</option>
            <option value="Medium">Medium</option>
            <option value="Low">Low</option>
          </select>
        </div>
      )}
    </div>
  );
}
