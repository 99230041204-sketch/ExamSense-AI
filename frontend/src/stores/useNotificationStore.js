import { create } from 'zustand';
import toast from 'react-hot-toast';

const useNotificationStore = create((set) => ({
  notifications: [],
  unreadCount: 0,
  loading: false,

  setNotifications: (notifications, unreadCount) =>
    set({ notifications, unreadCount: unreadCount ?? notifications.filter((n) => !n.is_read).length }),

  markAsRead: (id) =>
    set((s) => ({
      notifications: s.notifications.map((n) =>
        n.id === id ? { ...n, is_read: true } : n
      ),
      unreadCount: Math.max(0, s.unreadCount - 1),
    })),

  markAllRead: () =>
    set((s) => ({
      notifications: s.notifications.map((n) => ({ ...n, is_read: true })),
      unreadCount: 0,
    })),

  setLoading: (loading) => set({ loading }),

  showToast: (message, type = 'success') => {
    const opts = { duration: 3000, style: { fontSize: '0.875rem' } };
    switch (type) {
      case 'error':
        toast.error(message, opts);
        break;
      case 'loading':
        return toast.loading(message, opts);
      default:
        toast.success(message, opts);
    }
  },

  dismissToast: (id) => toast.dismiss(id),
}));

export default useNotificationStore;
