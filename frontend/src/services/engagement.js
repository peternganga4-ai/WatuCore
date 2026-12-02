import http from './http';
import { arrayResponse } from './arrayResponse';

const base = (id) => `/announcements/${id}`;

/**
 * Announcement engagement. Public comments and private replies come from
 * separate endpoints; the API never returns private replies in the public list.
 */
export const engagementService = {
  comments: async (id) => arrayResponse((await http.get(`${base(id)}/comments`)).data, 'Comments'),
  privateReplies: async (id) =>
    arrayResponse((await http.get(`${base(id)}/private-replies`)).data, 'Private replies'),
  comment: async (id, { body, visibility = 'public', parentId = null }) =>
    (await http.post(`${base(id)}/comments`, { body, visibility, parentId })).data,
  reactions: async (id) => (await http.get(`${base(id)}/reaction`)).data,
  reactors: async (id) => (await http.get(`${base(id)}/reactions`)).data,
  react: async (id, reaction) => (await http.put(`${base(id)}/reaction`, { reaction })).data,
  markRead: async (id) => (await http.post(`${base(id)}/read`)).data,
  acknowledge: async (id) => (await http.post(`${base(id)}/acknowledge`)).data,
  acknowledgements: async (id) =>
    arrayResponse((await http.get(`${base(id)}/acknowledgements`)).data, 'Acknowledgements'),
  statistics: async (id) => (await http.get(`${base(id)}/engagement`)).data,
  moderate: async (commentId, hidden) =>
    (await http.patch(`/announcement-comments/${commentId}/moderation`, { hidden })).data,
};
