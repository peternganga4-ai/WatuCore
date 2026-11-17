import http from './http';
import { arrayResponse, objectResponse } from './arrayResponse';

function historyRows(response) {
  if (Array.isArray(response)) return response;
  if (response && Array.isArray(response.history)) return response.history;
  throw new TypeError('Attendance history response must contain a history array.');
}

export const attendanceService = {
  records: async (params = {}) => {
    if (params.employeeId) {
      const { data } = await http.get(`/attendance/${params.employeeId}`);
      return historyRows(data);
    }
    const { data: raw } = await http.get('/attendance/today');
    const data = objectResponse(raw, 'Today attendance');
    if (!Object.prototype.hasOwnProperty.call(data, 'record')) {
      throw new TypeError('Today attendance response must include a record field.');
    }
    if (data.record == null) return [];
    if (typeof data.record === 'object' && !Array.isArray(data.record)) return [data.record];
    throw new TypeError('Today attendance response must contain a record object.');
  },
  today: async () => objectResponse((await http.get('/attendance/today')).data, 'Today attendance'),
  overview: async (params = {}) => {
    const data = objectResponse((await http.get('/attendance/overview', { params })).data, 'Attendance overview');
    const records = arrayResponse(data.records, 'Attendance records');
    const buckets = {};
    records.forEach((record) => {
      if (record.checkIn) {
        const hour = `${String(record.checkIn).slice(0, 2)}:00`;
        buckets[hour] = (buckets[hour] || 0) + 1;
      }
    });
    const byDepartment = arrayResponse(data.byDepartment, 'Attendance departments').map((department) => {
      const total = department.present + department.late + department.absent;
      return {
        ...department,
        name: department.label,
        total,
        rate: total ? Math.round(((department.present + department.late) / total) * 100) : 0,
      };
    });
    const trend = Object.entries(buckets)
      .sort(([a], [b]) => a.localeCompare(b))
      .map(([hour, checkIns]) => ({ hour, checkIns }));
    return { ...data, records, trend, byDepartment };
  },
  history: async (employeeId) => {
    const { data } = await http.get(`/attendance/${employeeId}`);
    return historyRows(data);
  },
  weeklyTrend: async () => arrayResponse((await http.get('/attendance/trend', { params: { days: 7 } })).data, 'Attendance weekly trend'),
  rateTrend: async () => arrayResponse((await http.get('/attendance/rate')).data, 'Attendance rate trend'),
  calendar: async (params = {}) => {
    const data = objectResponse((await http.get('/attendance/calendar', { params })).data, 'Attendance calendar');
    const days = arrayResponse(data.days, 'Attendance calendar days');
    return { ...data, days };
  },
  clockIn: async () => (await http.post('/attendance/clock-in', {})).data,
  clockOut: async () => (await http.post('/attendance/clock-out', {})).data,
  recordManual: async (payload) => (await http.post('/attendance/manual', { employeeRef: Number(payload.employee), date: payload.date, checkIn: payload.checkIn, checkOut: payload.checkOut, hours: payload.hours, note: payload.note })).data,
};
