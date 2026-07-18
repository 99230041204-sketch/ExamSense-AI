import { useEffect } from 'react';
import useAppStore from '../stores/useAppStore';

export default function useKeyboardShortcuts(navigate) {
  const { setCommandPaletteOpen, commandPaletteOpen } = useAppStore();

  useEffect(() => {
    const handler = (e) => {
      const isMeta = e.metaKey || e.ctrlKey;

      if (e.key === 'Escape' && commandPaletteOpen) {
        setCommandPaletteOpen(false);
        return;
      }

      if (isMeta && e.key === 'k') {
        e.preventDefault();
        setCommandPaletteOpen(!commandPaletteOpen);
        return;
      }

      if (isMeta && e.key === '/') {
        e.preventDefault();
        document.getElementById('global-search')?.focus();
        return;
      }

      if (commandPaletteOpen) return;

      if (isMeta) {
        const routes = {
          '1': '/app/feed',
          '2': '/app/quiz',
          '3': '/app/dashboard',
          '4': '/app/revision',
          '5': '/app/tutor',
          '6': '/app/bookmarks',
          '7': '/app/analytics',
        };
        if (routes[e.key] && navigate) {
          e.preventDefault();
          navigate(routes[e.key]);
        }
      }
    };

    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, [commandPaletteOpen, setCommandPaletteOpen, navigate]);
}
