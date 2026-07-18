import { useEffect, useRef, useCallback } from 'react';

export default function useInfiniteScroll({ callback, hasMore, loading, threshold = 200 }) {
  const observerRef = useRef(null);
  const sentinelRef = useRef(null);

  const handleObserver = useCallback(
    (entries) => {
      const [entry] = entries;
      if (entry.isIntersecting && hasMore && !loading) {
        callback();
      }
    },
    [callback, hasMore, loading]
  );

  useEffect(() => {
    const options = { root: null, rootMargin: `${threshold}px`, threshold: 0 };
    observerRef.current = new IntersectionObserver(handleObserver, options);

    const sentinel = sentinelRef.current;
    if (sentinel) observerRef.current.observe(sentinel);

    return () => {
      if (observerRef.current) observerRef.current.disconnect();
    };
  }, [handleObserver, threshold]);

  return sentinelRef;
}
