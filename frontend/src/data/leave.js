// Mock leave records. Replace with GET /api/v1/leave-requests.
export const leaveRequests = [
  { id: 'lv-001', employeeId: 'STG-0118', name: 'Brian Otieno', department: 'Engineering', type: 'Annual', start: '2026-11-24', end: '2026-11-28', days: 5, reason: 'Family vacation in Diani', status: 'Pending', appliedOn: '2026-11-11', approver: 'Kevin Ochieng' },
  { id: 'lv-002', employeeId: 'STG-0184', name: 'Cynthia Nekesa', department: 'Customer Support', type: 'Sick', start: '2026-11-12', end: '2026-11-13', days: 2, reason: 'Malaria — medical report attached', status: 'Approved', appliedOn: '2026-11-12', approver: 'Amina Wanjiru' },
  { id: 'lv-003', employeeId: 'STG-0163', name: 'Daniel Mwangi', department: 'Engineering', type: 'Annual', start: '2026-12-22', end: '2027-01-02', days: 9, reason: 'End-of-year break', status: 'Pending', appliedOn: '2026-11-10', approver: 'Kevin Ochieng' },
  { id: 'lv-004', employeeId: 'STG-0141', name: 'Faith Achieng', department: 'Marketing', type: 'Maternity', start: '2026-10-01', end: '2027-01-05', days: 90, reason: 'Maternity leave', status: 'Approved', appliedOn: '2026-09-15', approver: 'Amina Wanjiru' },
  { id: 'lv-005', employeeId: 'STG-0195', name: 'Mercy Chebet', department: 'Sales', type: 'Casual', start: '2026-11-18', end: '2026-11-19', days: 2, reason: 'Family emergency in Eldoret', status: 'Pending', appliedOn: '2026-11-12', approver: 'Samuel Kiprono' },
  { id: 'lv-006', employeeId: 'STG-0201', name: 'Titus Mutua', department: 'Engineering', type: 'Study', start: '2026-11-09', end: '2026-11-11', days: 3, reason: 'Final exams — Strathmore University', status: 'Approved', appliedOn: '2026-10-28', approver: 'Kevin Ochieng' },
  { id: 'lv-007', employeeId: 'STG-0208', name: 'Joyce Wambui', department: 'Marketing', type: 'Annual', start: '2026-10-20', end: '2026-10-22', days: 3, reason: 'Short home visit', status: 'Rejected', appliedOn: '2026-10-10', approver: 'Faith Achieng' },
  { id: 'lv-008', employeeId: 'STG-0221', name: 'Steve Odhiambo', department: 'Customer Support', type: 'Compassionate', start: '2026-11-05', end: '2026-11-07', days: 3, reason: 'Bereavement — grandparent', status: 'Approved', appliedOn: '2026-11-04', approver: 'Amina Wanjiru' },
  { id: 'lv-009', employeeId: 'STG-0245', name: 'George Ouma', department: 'Engineering', type: 'Annual', start: '2026-12-15', end: '2026-12-19', days: 5, reason: 'Holiday in Kisumu', status: 'Pending', appliedOn: '2026-11-13', approver: 'Kevin Ochieng' },
  { id: 'lv-010', employeeId: 'STG-0240', name: 'Stella Muthoni', department: 'Human Resources', type: 'Sick', start: '2026-10-29', end: '2026-10-30', days: 2, reason: 'Flu', status: 'Approved', appliedOn: '2026-10-28', approver: 'Amina Wanjiru' },
  { id: 'lv-011', employeeId: 'STG-0212', name: 'Alex Kiptoo', department: 'Engineering', type: 'Casual', start: '2026-11-20', end: '2026-11-20', days: 1, reason: 'University registration', status: 'Pending', appliedOn: '2026-11-13', approver: 'Brian Otieno' },
  { id: 'lv-012', employeeId: 'STG-0152', name: 'Samuel Kiprono', department: 'Sales', type: 'Paternity', start: '2026-12-01', end: '2026-12-14', days: 14, reason: 'Paternity leave', status: 'Approved', appliedOn: '2026-11-01', approver: 'Peter Njoroge' },
];

export const leaveTypes = [
  { id: 'lt-1', name: 'Annual', entitlement: 21, paid: true, carryOver: true, noticeDays: 14, color: '#5B2BEF' },
  { id: 'lt-2', name: 'Sick', entitlement: 14, paid: true, carryOver: false, noticeDays: 0, color: '#EF4444' },
  { id: 'lt-3', name: 'Casual', entitlement: 7, paid: true, carryOver: false, noticeDays: 1, color: '#F59E0B' },
  { id: 'lt-4', name: 'Maternity', entitlement: 90, paid: true, carryOver: false, noticeDays: 30, color: '#B3245F' },
  { id: 'lt-5', name: 'Paternity', entitlement: 14, paid: true, carryOver: false, noticeDays: 14, color: '#3B82F6' },
  { id: 'lt-6', name: 'Compassionate', entitlement: 5, paid: true, carryOver: false, noticeDays: 0, color: '#77758F' },
  { id: 'lt-7', name: 'Study', entitlement: 10, paid: false, carryOver: false, noticeDays: 7, color: '#16A36A' },
];

export const myLeaveBalances = [
  { type: 'Annual', taken: 7, entitled: 21, color: '#5B2BEF' },
  { type: 'Sick', taken: 1, entitled: 14, color: '#EF4444' },
  { type: 'Casual', taken: 0, entitled: 7, color: '#F59E0B' },
  { type: 'Compassionate', taken: 0, entitled: 5, color: '#77758F' },
];

export const leaveUsageByMonth = [
  { label: 'Jun', approved: 2, pending: 1, rejected: 0 },
  { label: 'Jul', approved: 3, pending: 0, rejected: 1 },
  { label: 'Aug', approved: 1, pending: 2, rejected: 0 },
  { label: 'Sep', approved: 4, pending: 1, rejected: 0 },
  { label: 'Oct', approved: 3, pending: 2, rejected: 1 },
  { label: 'Nov', approved: 3, pending: 4, rejected: 1 },
];
