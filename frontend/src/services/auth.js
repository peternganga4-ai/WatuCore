import http from './http';
export const authService = {
  login: async ({ email, password }) => (await http.post('/auth/login', { email, password })).data,
  register: async (payload) => (await http.post('/auth/register', payload)).data,
  verifyEmail: async (token) => (await http.post('/auth/verify-email', { token })).data,
  activateInvitation: async (payload) => (await http.post('/auth/activate-invitation', payload)).data,
  // The refresh token travels only in the httpOnly cookie, never in JavaScript.
  logout: async () => (await http.post('/auth/logout')).data,
  me: async () => (await http.get('/auth/me')).data,
  updateProfile: async (payload) => (await http.patch('/auth/me', payload)).data,
  changePassword: async (payload) => (await http.post('/auth/change-password', payload)).data,
};
