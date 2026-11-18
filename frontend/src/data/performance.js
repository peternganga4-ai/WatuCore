// Mock performance data. Replace with GET /api/v1/performance/reviews.
export const reviews = [
  { id: 'r-001', employeeId: 'STG-0003', name: 'Peter Njoroge', department: 'Operations', position: 'Chief Operating Officer', cycle: 'Q3 2026', score: 4.8, status: 'Completed', reviewer: 'Grace Mutiso', due: '2026-10-31', goalsMet: 5, goalsTotal: 5, feedback: 'Exceptional operational turnaround across all branches.' },
  { id: 'r-002', employeeId: 'STG-0171', name: 'Naomi Kariuki', department: 'Finance', position: 'Finance Director', cycle: 'Q3 2026', score: 4.8, status: 'Completed', reviewer: 'Peter Njoroge', due: '2026-10-31', goalsMet: 5, goalsTotal: 5, feedback: 'Delivered audit readiness ahead of schedule.' },
  { id: 'r-003', employeeId: 'STG-0120', name: 'Kevin Ochieng', department: 'Engineering', position: 'Engineering Manager', cycle: 'Q4 2026', score: 4.7, status: 'Reviewed', reviewer: 'Peter Njoroge', due: '2026-11-20', goalsMet: 4, goalsTotal: 5, feedback: 'Strong delivery; hiring target slipped by one role.' },
  { id: 'r-004', employeeId: 'STG-0042', name: 'Amina Wanjiru', department: 'Human Resources', position: 'Head of People', cycle: 'Q4 2026', score: 4.6, status: 'Pending', reviewer: 'Peter Njoroge', due: '2026-11-18', goalsMet: 3, goalsTotal: 5, feedback: '' },
  { id: 'r-005', employeeId: 'STG-0216', name: 'Ruth Atieno', department: 'Legal', position: 'Legal Counsel', cycle: 'Q4 2026', score: 4.6, status: 'Pending', reviewer: 'Peter Njoroge', due: '2026-11-22', goalsMet: 2, goalsTotal: 4, feedback: '' },
  { id: 'r-006', employeeId: 'STG-0152', name: 'Samuel Kiprono', department: 'Sales', position: 'Sales Manager', cycle: 'Q4 2026', score: 4.5, status: 'Reviewed', reviewer: 'Peter Njoroge', due: '2026-11-25', goalsMet: 4, goalsTotal: 5, feedback: 'Pipeline growth strong; margins soft.' },
  { id: 'r-007', employeeId: 'STG-0118', name: 'Brian Otieno', department: 'Engineering', position: 'Senior Frontend Engineer', cycle: 'Q4 2026', score: 4.4, status: 'Pending', reviewer: 'Kevin Ochieng', due: '2026-11-19', goalsMet: 3, goalsTotal: 4, feedback: '' },
  { id: 'r-008', employeeId: 'STG-0240', name: 'Stella Muthoni', department: 'Human Resources', position: 'HR Business Partner', cycle: 'Q4 2026', score: 4.4, status: 'Reviewed', reviewer: 'Amina Wanjiru', due: '2026-11-21', goalsMet: 4, goalsTotal: 5, feedback: 'Great employee relations work.' },
  { id: 'r-009', employeeId: 'STG-0195', name: 'Mercy Chebet', department: 'Sales', position: 'Sales Executive', cycle: 'Q4 2026', score: 4.3, status: 'Completed', reviewer: 'Samuel Kiprono', due: '2026-11-05', goalsMet: 5, goalsTotal: 5, feedback: 'Exceeded regional target by 18%.' },
  { id: 'r-010', employeeId: 'STG-0134', name: 'Wanjiku Kamau', department: 'Finance', position: 'Payroll Accountant', cycle: 'Q4 2026', score: 4.2, status: 'Pending', reviewer: 'Naomi Kariuki', due: '2026-11-26', goalsMet: 3, goalsTotal: 4, feedback: '' },
  { id: 'r-011', employeeId: 'STG-0245', name: 'George Ouma', department: 'Engineering', position: 'DevOps Engineer', cycle: 'Q4 2026', score: 4.2, status: 'Reviewed', reviewer: 'Kevin Ochieng', due: '2026-11-24', goalsMet: 3, goalsTotal: 4, feedback: 'Infrastructure reliability improved to 99.94%.' },
  { id: 'r-012', employeeId: 'STG-0201', name: 'Titus Mutua', department: 'Engineering', position: 'QA Engineer', cycle: 'Q4 2026', score: 4.1, status: 'Reviewed', reviewer: 'Kevin Ochieng', due: '2026-11-23', goalsMet: 3, goalsTotal: 4, feedback: 'Automation coverage up 22 points.' },
  { id: 'r-013', employeeId: 'STG-0190', name: 'Hassan Abdi', department: 'Operations', position: 'Logistics Coordinator', cycle: 'Q4 2026', score: 4.0, status: 'Pending', reviewer: 'Peter Njoroge', due: '2026-11-27', goalsMet: 2, goalsTotal: 4, feedback: '' },
  { id: 'r-014', employeeId: 'STG-0163', name: 'Daniel Mwangi', department: 'Engineering', position: 'Backend Engineer', cycle: 'Q4 2026', score: 3.9, status: 'Pending', reviewer: 'Kevin Ochieng', due: '2026-11-28', goalsMet: 2, goalsTotal: 4, feedback: '' },
];

export const departmentPerformance = [
  { label: 'Engineering', value: 4.3 },
  { label: 'Finance', value: 4.5 },
  { label: 'Human Resources', value: 4.5 },
  { label: 'Sales', value: 4.4 },
  { label: 'Marketing', value: 3.8 },
  { label: 'Operations', value: 4.4 },
  { label: 'Customer Support', value: 3.8 },
  { label: 'Legal', value: 4.6 },
];

export const performanceTrend = [
  { label: 'Q4 2025', value: 3.9 }, { label: 'Q1 2026', value: 4.0 }, { label: 'Q2 2026', value: 4.1 },
  { label: 'Q3 2026', value: 4.3 }, { label: 'Q4 2026', value: 4.2 },
];

export const competencies = [
  { label: 'Delivery', value: 4.5, target: 4.0 },
  { label: 'Quality', value: 4.2, target: 4.0 },
  { label: 'Collaboration', value: 4.6, target: 4.0 },
  { label: 'Ownership', value: 4.4, target: 4.0 },
  { label: 'Communication', value: 4.0, target: 4.0 },
  { label: 'Innovation', value: 3.8, target: 4.0 },
];

export const myGoals = [
  { id: 'g-1', title: 'Ship design system v2 across the web app', progress: 80, due: '2026-12-15', weight: 30, status: 'On Track' },
  { id: 'g-2', title: 'Reduce frontend bundle size by 25%', progress: 65, due: '2026-11-30', weight: 20, status: 'At Risk' },
  { id: 'g-3', title: 'Mentor two junior engineers', progress: 100, due: '2026-11-01', weight: 20, status: 'Completed' },
  { id: 'g-4', title: 'Improve accessibility score to 95+', progress: 45, due: '2026-12-31', weight: 30, status: 'On Track' },
];
