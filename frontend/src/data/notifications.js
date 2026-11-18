// Mock notification feed. Replace with GET /api/v1/notifications.
export const notifications = [
  { id: 'n-001', category: 'Leave', title: 'Leave request awaiting approval', body: 'Brian Otieno requested 5 days of annual leave from 24 November.', time: '2026-11-13T08:20:00', read: false, important: true, link: '/leave', actor: 'Brian Otieno' },
  { id: 'n-002', category: 'Payroll', title: 'November payroll draft ready', body: 'October payroll was approved. November draft is ready for review.', time: '2026-11-13T07:45:00', read: false, important: true, link: '/payroll', actor: 'System' },
  { id: 'n-003', category: 'Attendance', title: '3 employees arrived late today', body: 'Brian Otieno, Wanjiku Kamau and Cynthia Nekesa clocked in after 08:30.', time: '2026-11-13T07:30:00', read: false, important: false, link: '/attendance', actor: 'System' },
  { id: 'n-004', category: 'Performance', title: 'Q4 performance review due', body: 'Your review for Brian Otieno is due on 19 November 2026.', time: '2026-11-12T16:10:00', read: false, important: false, link: '/performance', actor: 'Amina Wanjiru' },
  { id: 'n-005', category: 'Announcements', title: 'End-of-year townhall on 5 December', body: 'All staff are invited to the Nairobi HQ auditorium at 3:00 PM EAT.', time: '2026-11-12T11:00:00', read: false, important: true, link: '/notifications', actor: 'Peter Njoroge' },
  { id: 'n-006', category: 'System', title: 'Backup completed successfully', body: 'Nightly database backup finished at 02:04 EAT. 412 MB archived.', time: '2026-11-12T02:04:00', read: true, important: false, link: '/settings', actor: 'System' },
  { id: 'n-007', category: 'Leave', title: 'Leave request rejected', body: 'Joyce Wambui’s annual leave request was rejected by Faith Achieng.', time: '2026-11-11T14:00:00', read: true, important: false, link: '/leave', actor: 'Faith Achieng' },
  { id: 'n-008', category: 'Other', title: 'New employee added', body: 'Cynthia Nekesa was added to Customer Support on probation.', time: '2026-11-10T09:22:00', read: true, important: false, link: '/employees', actor: 'Amina Wanjiru' },
  { id: 'n-009', category: 'Payroll', title: 'Payslip download ready', body: 'Your October 2026 payslip is available in My Payslips.', time: '2026-11-01T08:00:00', read: true, important: false, link: '/payroll', actor: 'System' },
  { id: 'n-010', category: 'System', title: 'Password policy updated', body: 'Minimum password length increased to 12 characters company-wide.', time: '2026-10-30T15:30:00', read: true, important: false, link: '/settings', actor: 'Peter Njoroge' },
  { id: 'n-011', category: 'Announcements', title: 'Updated medical cover with AAR', body: 'Enhanced outpatient limits effective 1 December 2026.', time: '2026-10-28T10:15:00', read: true, important: false, link: '/notifications', actor: 'Amina Wanjiru' },
  { id: 'n-012', category: 'Attendance', title: 'Missed clock-out flagged', body: 'Hassan Abdi had no clock-out on 11 November. Please regularise.', time: '2026-11-12T19:05:00', read: true, important: false, link: '/attendance', actor: 'System' },
];

export const announcementFeed = [
  { id: 'an-1', title: 'End-of-year townhall — 5 December', body: 'Join the leadership team for a review of 2026 and our 2027 priorities. Nairobi HQ auditorium, 3:00 PM EAT. Remote colleagues can join via Google Meet.', date: '2026-11-12', author: 'Peter Njoroge', category: 'Company' },
  { id: 'an-2', title: 'Updated medical cover with AAR', body: 'Outpatient limits increase to KES 300,000 per family per year, and dental is now included. Cards will be reissued in December.', date: '2026-10-28', author: 'Amina Wanjiru', category: 'Benefits' },
  { id: 'an-3', title: 'November payroll cut-off reminder', body: 'All leave and overtime claims for November must be submitted by 22 November for inclusion in this month’s payroll run.', date: '2026-10-22', author: 'Naomi Kariuki', category: 'Payroll' },
];

export const notificationPreferences = {
  email: { leave: true, payroll: true, performance: true, announcements: true, system: false },
  sms: { leave: true, payroll: false, performance: false, announcements: false, system: false },
  inApp: { leave: true, payroll: true, performance: true, announcements: true, system: true },
};
