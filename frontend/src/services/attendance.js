import http from './http';
import { arrayResponse, objectResponse } from './arrayResponse';

// Accepts the bare array or the { history } envelope; anything else is a contract
// break, never silently treated as "no attendance".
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
    // A missing field breaks the contract; `record: null` just means no clock-in yet today.
    if (!Object.prototype.hasOwnProperty.call(data, 'record')) {
      throw new TypeError('Today attendance response must include a record field.');
    }
    if (data.record == null) return [];
    if (typeof data.record === 'object' && !Array.isArray(data.record)) return [data.record];
    throw new TypeError('Today attendance response must contain a record object.');
  },
  // One employee's records plus the API's own summary (rate over working days).
  historyWithSummary: async (employeeId) => {
    const { data } = await http.get(`/attendance/${employeeId}`);
    return { history: historyRows(data), summary: data?.summary ?? null };
  },
  today: async () => objectResponse((await http.get('/attendance/today')).data, 'Today attendance'),
  overview: async (params = {}) => {
    const data = objectResponse((await http.get('/attendance/overview', { params })).data, 'Attendance overview');
    const records = arrayResponse(data.records, 'Attendance records');
    // Check-ins per hour for the arrivals chart, counted from the rows already returned.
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
        // Late arrivals count as attended, as on the server's dashboards.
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
  // Sends the form's hour preview, which the API currently trusts (see manual_entry).
  recordManual: async (payload) => (await http.post('/attendance/manual', { employeeRef: Number(payload.employee), date: payload.date, checkIn: payload.checkIn, checkOut: payload.checkOut, hours: payload.hours, note: payload.note })).data,
};
