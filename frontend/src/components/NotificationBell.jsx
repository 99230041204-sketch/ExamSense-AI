import { useState, useEffect, useRef } from 'react';
import { Bell, Check } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { getNotifications, markNotificationRead } from '../api';
import useNotificationStore from '../stores/useNotificationStore';

export default function NotificationBell({ userId }) {
  const { notifications, unreadCount, setNotifications, markAsRead, setLoading } = useNotificationStore();
  const [open, setOpen] = useState(false);
  const ref = useRef(null);

  useEffect(() => { loadNotifications(); }, []);

  useEffect(() => {
    const handler = (e) => {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false);
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  const loadNotifications = async () => {
    setLoading(true);
    try {
      const response = await getNotifications(userId);
      setNotifications(
        response.data.notifications || [],
        response.data.unread_count
      );
    } catch (err) {
      console.error('Failed to load notifications', err);
    } finally {
      setLoading(false);
    }
  };

  const handleClick = async (notification) => {
    if (!notification.is_read) {
      try {
        await markNotificationRead(notification.id);
        markAsRead(notification.id);
      } catch (err) {
        console.error('Failed to mark notification read', err);
      }
    }
  };

  return (
    <div className="relative" ref={ref}>
      <button
        onClick={() => setOpen(!open)}
        className="relative p-2 rounded-lg bg-[var(--border-subtle)] hover:bg-[var(--border-color)] transition-colors"
        aria-label="Notifications"
      >
        <Bell size={18} className="text-[var(--text-secondary)]" />
        {unreadCount > 0 && (
          <span className="notification-dot">{unreadCount > 9 ? '9+' : unreadCount}</span>
        )}
      </button>

      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: 8, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 8, scale: 0.95 }}
            transition={{ duration: 0.15 }}
            className="absolute right-0 mt-2 w-80 glass-panel z-50 max-h-96 overflow-y-auto"
          >
            <div className="px-4 py-3 border-b border-[var(--border-color)] flex items-center justify-between">
              <span className="text-sm font-semibold text-[var(--text-primary)]">Notifications</span>
              {unreadCount > 0 && (
                <span className="text-xs text-[var(--color-primary)]">{unreadCount} new</span>
              )}
            </div>
            {notifications.length === 0 ? (
              <p className="p-6 text-sm text-[var(--text-muted)] text-center">No notifications</p>
            ) : (
              notifications.map((n) => (
                <button
                  key={n.id}
                  onClick={() => handleClick(n)}
                  className={`w-full text-left p-3 border-b border-[var(--border-color)] text-sm transition-colors hover:bg-[var(--border-subtle)] ${
                    n.is_read ? 'text-[var(--text-muted)]' : 'text-[var(--text-primary)] font-medium bg-[var(--color-primary)]/5'
                  }`}
                >
                  <div className="flex items-start gap-2">
                    {!n.is_read && <span className="w-2 h-2 rounded-full bg-[var(--color-primary)] mt-1.5 shrink-0" />}
                    <span className="flex-1">{n.message}</span>
                    {n.is_read && <Check size={14} className="text-[var(--text-muted)] shrink-0 mt-0.5" />}
                  </div>
                </button>
              ))
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
