// Mock recruitment data. Replace with GET /api/v1/jobs and /api/v1/applications.
export const jobs = [
  {
    id: 'j-001', title: 'Senior Product Designer', department: 'Engineering', location: 'Nairobi HQ (Hybrid)',
    type: 'Full-time', description: 'Own end-to-end product design for our customer-facing platform, from discovery through delivery.',
    requirements: '5+ years product design experience; strong Figma and design system practice; SaaS background preferred.',
    deadline: '2026-11-28', status: 'Open', posted: '2026-11-02', applications: 34, shortlisted: 8, hired: 0,
    salaryRange: 'KES 240,000 – 320,000', hiringManager: 'Kevin Ochieng',
  },
  {
    id: 'j-002', title: 'Payroll Accountant', department: 'Finance', location: 'Nairobi HQ',
    type: 'Full-time', description: 'Run monthly payroll for a 150-person organisation and manage statutory compliance filings.',
    requirements: 'CPA Part II finalist; 3+ years payroll experience; strong knowledge of Kenyan statutory deductions.',
    deadline: '2026-12-05', status: 'Open', posted: '2026-11-06', applications: 21, shortlisted: 5, hired: 1,
    salaryRange: 'KES 180,000 – 240,000', hiringManager: 'Naomi Kariuki',
  },
  {
    id: 'j-003', title: 'Field Sales Executive (Eldoret)', department: 'Sales', location: 'Eldoret Branch',
    type: 'Full-time', description: 'Grow our regional customer base across the Rift Valley territory.',
    requirements: 'Diploma or degree; 2+ years B2B sales; own reliable transport.',
    deadline: '2026-11-20', status: 'Open', posted: '2026-10-24', applications: 47, shortlisted: 12, hired: 0,
    salaryRange: 'KES 120,000 + commission', hiringManager: 'Samuel Kiprono',
  },
  {
    id: 'j-004', title: 'Customer Support Officer', department: 'Customer Support', location: 'Nairobi HQ',
    type: 'Contract', description: 'Serve customers across phone, email and WhatsApp during EAT business hours.',
    requirements: 'Excellent written English and Swahili; 1+ year support experience; CRM familiarity.',
    deadline: '2026-11-14', status: 'Open', posted: '2026-10-18', applications: 63, shortlisted: 15, hired: 2,
    salaryRange: 'KES 75,000 – 95,000', hiringManager: 'Amina Wanjiru',
  },
  {
    id: 'j-005', title: 'Marketing Intern', department: 'Marketing', location: 'Nairobi HQ',
    type: 'Internship', description: 'Support campaign execution, content production and social media scheduling.',
    requirements: 'Ongoing degree in marketing or communications; strong writing portfolio.',
    deadline: '2026-10-31', status: 'Closed', posted: '2026-09-28', applications: 88, shortlisted: 20, hired: 1,
    salaryRange: 'KES 30,000 stipend', hiringManager: 'Faith Achieng',
  },
  {
    id: 'j-006', title: 'Legal & Compliance Officer', department: 'Legal', location: 'Kisumu Branch',
    type: 'Full-time', description: 'Manage contracts, regulatory filings and data protection compliance.',
    requirements: 'LLB, Advocate of the High Court of Kenya; 4+ years corporate practice.',
    deadline: '2026-12-18', status: 'Draft', posted: '—', applications: 0, shortlisted: 0, hired: 0,
    salaryRange: 'KES 260,000 – 340,000', hiringManager: 'Ruth Atieno',
  },
];

export const applications = [
  { id: 'c-001', name: 'Grace Ouma', email: 'grace.ouma@gmail.com', phone: '+254 712 004 558', jobId: 'j-001', jobTitle: 'Senior Product Designer', stage: 'Shortlisted', applied: '2026-11-05', score: 4.4, experience: '6 years', location: 'Nairobi', notes: 'Strong design system portfolio — Airbnb and Twiga Foods.' },
  { id: 'c-002', name: 'Emmanuel Wekesa', email: 'e.wekesa@outlook.com', phone: '+254 733 118 002', jobId: 'j-001', jobTitle: 'Senior Product Designer', stage: 'Interviewed', applied: '2026-11-04', score: 4.1, experience: '5 years', location: 'Nairobi', notes: 'Good craft, weaker on research methods.' },
  { id: 'c-003', name: 'Fatuma Ali', email: 'fatuma.ali@gmail.com', phone: '+254 705 662 118', jobId: 'j-002', jobTitle: 'Payroll Accountant', stage: 'Hired', applied: '2026-11-07', score: 4.7, experience: '4 years', location: 'Nairobi', notes: 'Offer accepted, starts 2 December.' },
  { id: 'c-004', name: 'Isaac Njoroge', email: 'isaac.njoroge@gmail.com', phone: '+254 719 885 004', jobId: 'j-002', jobTitle: 'Payroll Accountant', stage: 'Shortlisted', applied: '2026-11-08', score: 3.9, experience: '3 years', location: 'Nairobi', notes: 'Solid statutory knowledge.' },
  { id: 'c-005', name: 'Pauline Atieno', email: 'pauline.a@gmail.com', phone: '+254 724 330 887', jobId: 'j-003', jobTitle: 'Field Sales Executive (Eldoret)', stage: 'Offered', applied: '2026-10-26', score: 4.3, experience: '4 years', location: 'Eldoret', notes: 'Offer sent — awaiting signature.' },
  { id: 'c-006', name: 'Eric Kimani', email: 'eric.kimani@gmail.com', phone: '+254 701 442 003', jobId: 'j-003', jobTitle: 'Field Sales Executive (Eldoret)', stage: 'Applied', applied: '2026-11-11', score: null, experience: '2 years', location: 'Nakuru', notes: '' },
  { id: 'c-007', name: 'Lilian Achieng', email: 'lilian.a@yahoo.com', phone: '+254 715 880 223', jobId: 'j-004', jobTitle: 'Customer Support Officer', stage: 'Interviewed', applied: '2026-10-22', score: 4.0, experience: '2 years', location: 'Nairobi', notes: 'Strong Swahili and English.' },
  { id: 'c-008', name: 'Victor Mutiso', email: 'victor.mutiso@gmail.com', phone: '+254 748 221 005', jobId: 'j-004', jobTitle: 'Customer Support Officer', stage: 'Hired', applied: '2026-10-19', score: 4.2, experience: '3 years', location: 'Machakos', notes: 'Started 3 November.' },
  { id: 'c-009', name: 'Jane Wanjala', email: 'jane.wanjala@gmail.com', phone: '+254 706 113 887', jobId: 'j-005', jobTitle: 'Marketing Intern', stage: 'Hired', applied: '2026-10-02', score: 3.8, experience: '0 years', location: 'Nairobi', notes: 'Internship completed.' },
  { id: 'c-010', name: 'Collins Kipchoge', email: 'collins.k@gmail.com', phone: '+254 711 220 884', jobId: 'j-003', jobTitle: 'Field Sales Executive (Eldoret)', stage: 'Shortlisted', applied: '2026-10-30', score: 3.7, experience: '3 years', location: 'Kericho', notes: 'Needs territory review.' },
  { id: 'c-011', name: 'Mary Nekesa', email: 'mary.nekesa@gmail.com', phone: '+254 790 004 221', jobId: 'j-004', jobTitle: 'Customer Support Officer', stage: 'Applied', applied: '2026-11-12', score: null, experience: '1 year', location: 'Bungoma', notes: '' },
  { id: 'c-012', name: 'Dennis Barasa', email: 'dennis.b@gmail.com', phone: '+254 722 887 002', jobId: 'j-001', jobTitle: 'Senior Product Designer', stage: 'Applied', applied: '2026-11-12', score: null, experience: '7 years', location: 'Kakamega', notes: '' },
];

export const interviews = [
  { id: 'i-001', candidate: 'Emmanuel Wekesa', job: 'Senior Product Designer', type: 'Technical interview', date: '2026-11-14', time: '10:00', panel: 'Kevin Ochieng, Brian Otieno', mode: 'Google Meet', status: 'Scheduled' },
  { id: 'i-002', candidate: 'Isaac Njoroge', job: 'Payroll Accountant', type: 'Competency interview', date: '2026-11-15', time: '14:30', panel: 'Naomi Kariuki, Wanjiku Kamau', mode: 'In person', status: 'Scheduled' },
  { id: 'i-003', candidate: 'Collins Kipchoge', job: 'Field Sales Executive', type: 'Panel interview', date: '2026-11-18', time: '09:00', panel: 'Samuel Kiprono, Mercy Chebet', mode: 'Eldoret branch', status: 'Scheduled' },
  { id: 'i-004', candidate: 'Lilian Achieng', job: 'Customer Support Officer', type: 'Final interview', date: '2026-11-10', time: '11:00', panel: 'Amina Wanjiru', mode: 'Nairobi HQ', status: 'Completed' },
];
