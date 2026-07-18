import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

export const api = axios.create({
  baseURL: API_BASE_URL,
});

export const getFeed = (userId) => api.get(`/feed/${userId}`);
export const getProfile = (userId) => api.get(`/users/profile/${userId}`);
export const getRevisions = (userId) => api.get(`/revision/${userId}`);
export const getQuiz = (userId, limit = 5) => api.get(`/quiz/${userId}?limit=${limit}`);
export const submitQuizAnswer = (payload) => api.post('/quiz/submit', payload);
export const chatWithTutor = (userId, message) => api.post('/tutor/chat', { user_id: userId, message });
export const markArticleRead = (userId, articleId) => api.post('/articles/mark-read', { user_id: userId, article_id: articleId });
export const getDashboard = (userId) => api.get(`/users/dashboard/${userId}`);
export const completeRevision = (payload) => api.post('/revision/complete', payload);
export const addBookmark = (userId, articleId) => api.post('/bookmarks', { user_id: userId, article_id: articleId });
export const removeBookmark = (userId, articleId) => api.delete('/bookmarks', { data: { user_id: userId, article_id: articleId } });
export const getBookmarks = (userId) => api.get(`/bookmarks/${userId}`);
export const searchArticles = (params) => api.get('/articles/search', { params });
export const getNotifications = (userId) => api.get(`/notifications/${userId}`);
export const markNotificationRead = (notificationId) => api.post(`/notifications/${notificationId}/read`);
export const getArticle = (articleId) => api.get(`/articles/${articleId}`);
export const getQuizResults = (userId) => api.get(`/quiz/results/${userId}`);
export const updateProfile = (userId, payload) => api.put(`/profile/${userId}`, payload);