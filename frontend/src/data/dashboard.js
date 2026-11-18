// Mock dashboard series. Replace with GET /api/v1/dashboard/summary.
export const hrStats = {
  totalEmployees: 22,
  totalEmployeesChange: 4.8,
  attendanceRate: 95.2,
  attendanceRateChange: 1.1,
  pendingLeave: 5,
  pendingLeaveChange: -2,
  monthlyPayroll: 5104000,
  monthlyPayrollChange: 2.4,
};

export const headcountByDepartment = [
  { label: 'Engineering', value: 5, color: '#5B2BEF' },
  { label: 'Operations', value: 4, color: '#A78BFA' },
  { label: 'Finance', value: 3, color: '#241B63' },
  { label: 'Marketing', value: 3, color: '#F59E0B' },
  { label: 'HR', value: 2, color: '#16A36A' },
  { label: 'Sales', value: 2, color: '#3B82F6' },
  { label: 'Support', value: 2, color: '#EF4444' },
  { label: 'Legal', value: 1, color: '#8B7FE8' },
];

export const employmentMix = [
  { label: 'Full-time', value: 17, color: '#5B2BEF' },
  { label: 'Contract', value: 2, color: '#A78BFA' },
  { label: 'Part-time', value: 1, color: '#F59E0B' },
  { label: 'Internship', value: 2, color: '#3B82F6' },
];

export const recentActivities = [
  { id: 'ac-1', type: 'leave', title: 'Leave request submitted', detail: 'Brian Otieno — 5 days annual leave', time: '2026-11-13T08:20:00', actor: 'Brian Otieno' },
  { id: 'ac-2', type: 'employee', title: 'New employee onboarded', detail: 'Alex Kiptoo joined Engineering (Internship)', time: '2026-11-12T14:10:00', actor: 'Amina Wanjiru' },
  { id: 'ac-3', type: 'payroll', title: 'October payroll marked paid', detail: '22 employees — KES 5,104,000 gross', time: '2026-11-11T17:40:00', actor: 'Wanjiku Kamau' },
  { id: 'ac-4', type: 'performance', title: 'Performance review completed', detail: 'Mercy Chebet — score 4.3/5.0', time: '2026-11-11T11:05:00', actor: 'Samuel Kiprono' },
  { id: 'ac-5', type: 'recruitment', title: 'Candidate shortlisted', detail: 'Grace Ouma — Senior Product Designer', time: '2026-11-10T09:35:00', actor: 'Kevin Ochieng' },
  { id: 'ac-6', type: 'attendance', title: 'Attendance regularised', detail: 'Hassan Abdi — missing clock-out corrected', time: '2026-11-10T08:15:00', actor: 'Amina Wanjiru' },
];


export const upcomingEvents = [
  { id: 'ev-1', title: 'Q4 performance review deadline', date: '2026-11-20', type: 'Performance', tone: 'warning' },
  { id: 'ev-2', title: 'November payroll run', date: '2026-11-27', type: 'Payroll', tone: 'brand' },
  { id: 'ev-3', title: 'End-of-year townhall', date: '2026-12-05', type: 'Company', tone: 'info' },
  { id: 'ev-4', title: 'Engineering interview — Emmanuel Wekesa', date: '2026-11-14', type: 'Recruitment', tone: 'success' },
  { id: 'ev-5', title: 'SHA compliance filing', date: '2026-11-15', type: 'Compliance', tone: 'danger' },
];


export const employeeDashboard = {
  greeting: 'Karibu',
  attendanceThisMonth: 18,
  attendanceTarget: 21,
  leaveBalance: 14,
  nextPayslip: '2026-11-28',
  nextPayslipAmount: 313000,
  pendingRequests: 1,
  goalsOnTrack: 3,
};
