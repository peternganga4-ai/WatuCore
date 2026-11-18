// Mock attendance records. Replace with GET /api/v1/attendance.
const mk = (id, employeeId, name, department, date, checkIn, checkOut, status, lateMin = 0) => ({
  id, employeeId, name, department, date, checkIn, checkOut, status, lateMin,
});

export const attendanceToday = [
  mk('a-001', 'STG-0003', 'Peter Njoroge', 'Operations', '2026-11-13', '07:52', '17:40', 'Present'),
  mk('a-002', 'STG-0042', 'Amina Wanjiru', 'Human Resources', '2026-11-13', '08:04', '17:15', 'Present'),
  mk('a-003', 'STG-0118', 'Brian Otieno', 'Engineering', '2026-11-13', '09:12', null, 'Late', 42),
  mk('a-004', 'STG-0120', 'Kevin Ochieng', 'Engineering', '2026-11-13', '07:45', '18:02', 'Present'),
  mk('a-005', 'STG-0134', 'Wanjiku Kamau', 'Finance', '2026-11-13', '08:21', null, 'Late', 21),
  mk('a-006', 'STG-0141', 'Faith Achieng', 'Marketing', '2026-11-13', null, null, 'Absent'),
  mk('a-007', 'STG-0152', 'Samuel Kiprono', 'Sales', '2026-11-13', '07:58', '17:30', 'Present'),
  mk('a-008', 'STG-0163', 'Daniel Mwangi', 'Engineering', '2026-11-13', '08:00', null, 'Present'),
  mk('a-009', 'STG-0171', 'Naomi Kariuki', 'Finance', '2026-11-13', '07:35', '17:55', 'Present'),
  mk('a-010', 'STG-0184', 'Cynthia Nekesa', 'Customer Support', '2026-11-13', '08:47', null, 'Late', 47),
  mk('a-011', 'STG-0190', 'Hassan Abdi', 'Operations', '2026-11-13', null, null, 'Absent'),
  mk('a-012', 'STG-0195', 'Mercy Chebet', 'Sales', '2026-11-13', '08:02', null, 'Present'),
  mk('a-013', 'STG-0201', 'Titus Mutua', 'Engineering', '2026-11-13', '07:50', '17:20', 'Present'),
  mk('a-014', 'STG-0208', 'Joyce Wambui', 'Marketing', '2026-11-13', '08:14', null, 'Present'),
  mk('a-015', 'STG-0212', 'Alex Kiptoo', 'Engineering', '2026-11-13', '08:30', null, 'Late', 30),
  mk('a-016', 'STG-0216', 'Ruth Atieno', 'Legal', '2026-11-13', '07:44', '17:10', 'Present'),
  mk('a-017', 'STG-0221', 'Steve Odhiambo', 'Customer Support', '2026-11-13', '08:00', null, 'Present'),
  mk('a-018', 'STG-0228', 'Lydia Wairimu', 'Finance', '2026-11-13', null, null, 'Absent'),
  mk('a-019', 'STG-0233', 'Michael Barasa', 'Operations', '2026-11-13', '07:56', '17:48', 'Present'),
  mk('a-020', 'STG-0240', 'Stella Muthoni', 'Human Resources', '2026-11-13', '08:06', null, 'Present'),
  mk('a-021', 'STG-0245', 'George Ouma', 'Engineering', '2026-11-13', '08:09', null, 'Present'),
];

export const attendanceHistory = [
  { date: '2026-11-12', checkIn: '07:58', checkOut: '17:35', status: 'Present', hours: '8h 37m', note: '' },
  { date: '2026-11-11', checkIn: '08:03', checkOut: '17:20', status: 'Present', hours: '8h 17m', note: '' },
  { date: '2026-11-10', checkIn: '09:14', checkOut: '18:05', status: 'Late', hours: '8h 51m', note: 'Traffic on Thika Road' },
  { date: '2026-11-07', checkIn: '07:50', checkOut: '17:42', status: 'Present', hours: '8h 52m', note: '' },
  { date: '2026-11-06', checkIn: '08:00', checkOut: '17:15', status: 'Present', hours: '8h 15m', note: '' },
  { date: '2026-11-05', checkIn: null, checkOut: null, status: 'Leave', hours: '—', note: 'Annual leave (1 day)' },
  { date: '2026-11-04', checkIn: '07:47', checkOut: '17:30', status: 'Present', hours: '8h 43m', note: '' },
  { date: '2026-11-03', checkIn: '08:12', checkOut: '17:55', status: 'Present', hours: '8h 43m', note: '' },
  { date: '2026-10-31', checkIn: '07:55', checkOut: '17:22', status: 'Present', hours: '8h 27m', note: '' },
  { date: '2026-10-30', checkIn: '08:05', checkOut: '17:12', status: 'Present', hours: '8h 07m', note: '' },
];

export const attendanceTrend = [
  { label: 'Mon', present: 18, late: 3, absent: 1 },
  { label: 'Tue', present: 19, late: 2, absent: 1 },
  { label: 'Wed', present: 17, late: 4, absent: 1 },
  { label: 'Thu', present: 18, late: 2, absent: 2 },
  { label: 'Fri', present: 17, late: 3, absent: 2 },
  { label: 'Sat', present: 6, late: 0, absent: 0 },
];

export const attendanceRateTrend = [
  { label: 'Jun', value: 91.2 }, { label: 'Jul', value: 92.8 }, { label: 'Aug', value: 90.4 },
  { label: 'Sep', value: 93.6 }, { label: 'Oct', value: 94.1 }, { label: 'Nov', value: 95.2 },
];

// Calendar marks used by the attendance calendar view.
export const attendanceCalendar = {
  4: 'present', 5: 'present', 6: 'late', 7: 'present',
  10: 'late', 11: 'present', 12: 'present', 13: 'present',
  17: 'present', 18: 'present', 19: 'leave', 20: 'present',
  24: 'present', 25: 'present', 26: 'absent', 27: 'present',
};
