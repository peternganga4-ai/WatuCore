// Mock payroll. IMPORTANT: statutory figures below are illustrative placeholders,
// NOT legally accurate Kenyan PAYE/NSSF/SHA/AHL computations. Real figures must
// come from the backend payroll engine using current KRA/NSSF/SHA/AHL schedules.
export const payrollRuns = [
  { id: 'pr-2026-10', period: 'October 2026', runDate: '2026-10-28', employees: 22, gross: 4985000, deductions: 1213400, net: 3771600, status: 'Paid' },
  { id: 'pr-2026-09', period: 'September 2026', runDate: '2026-09-28', employees: 21, gross: 4792000, deductions: 1168200, net: 3623800, status: 'Paid' },
  { id: 'pr-2026-08', period: 'August 2026', runDate: '2026-08-28', employees: 21, gross: 4750000, deductions: 1155400, net: 3594600, status: 'Paid' },
  { id: 'pr-2026-11', period: 'November 2026', runDate: '—', employees: 22, gross: 5104000, deductions: 1242200, net: 3861800, status: 'Draft' },
];

const row = (id, employeeId, name, department, basic, allowances, gross, paye, nssf, sha, ahl, other) => {
  const deductions = paye + nssf + sha + ahl + other;
  return { id, employeeId, name, department, basic, allowances, gross, paye, nssf, sha, ahl, other, deductions, net: gross - deductions };
};

export const payrollRegister = [
  row('p-001', 'STG-0003', 'Peter Njoroge', 'Operations', 385000, 95000, 480000, 142500, 2160, 12900, 7200, 5000),
  row('p-002', 'STG-0042', 'Amina Wanjiru', 'Human Resources', 320000, 70000, 390000, 111800, 2160, 10530, 5850, 0),
  row('p-003', 'STG-0118', 'Brian Otieno', 'Engineering', 265000, 48000, 313000, 85600, 2160, 8451, 4695, 0),
  row('p-004', 'STG-0120', 'Kevin Ochieng', 'Engineering', 340000, 80000, 420000, 121800, 2160, 11340, 6300, 0),
  row('p-005', 'STG-0134', 'Wanjiku Kamau', 'Finance', 215000, 35000, 250000, 62300, 2160, 6750, 3750, 0),
  row('p-006', 'STG-0141', 'Faith Achieng', 'Marketing', 240000, 42000, 282000, 74100, 2160, 7614, 4230, 0),
  row('p-007', 'STG-0152', 'Samuel Kiprono', 'Sales', 275000, 60000, 335000, 93400, 2160, 9045, 5025, 0),
  row('p-008', 'STG-0163', 'Daniel Mwangi', 'Engineering', 195000, 30000, 225000, 53700, 2160, 6075, 3375, 0),
  row('p-009', 'STG-0171', 'Naomi Kariuki', 'Finance', 410000, 110000, 520000, 159300, 2160, 14040, 7800, 8000),
  row('p-010', 'STG-0184', 'Cynthia Nekesa', 'Customer Support', 105000, 15000, 120000, 20900, 2160, 3240, 1800, 0),
  row('p-011', 'STG-0190', 'Hassan Abdi', 'Operations', 130000, 20000, 150000, 29300, 2160, 4050, 2250, 0),
  row('p-012', 'STG-0195', 'Mercy Chebet', 'Sales', 145000, 45000, 190000, 41200, 2160, 5130, 2850, 0),
  row('p-013', 'STG-0201', 'Titus Mutua', 'Engineering', 175000, 25000, 200000, 44900, 2160, 5400, 3000, 0),
  row('p-014', 'STG-0208', 'Joyce Wambui', 'Marketing', 160000, 22000, 182000, 38700, 2160, 4914, 2730, 0),
  row('p-015', 'STG-0212', 'Alex Kiptoo', 'Engineering', 45000, 8000, 53000, 3600, 2160, 1431, 795, 0),
  row('p-016', 'STG-0216', 'Ruth Atieno', 'Legal', 300000, 55000, 355000, 103400, 2160, 9585, 5325, 3000),
  row('p-017', 'STG-0240', 'Stella Muthoni', 'Human Resources', 220000, 38000, 258000, 64700, 2160, 6966, 3870, 0),
  row('p-018', 'STG-0245', 'George Ouma', 'Engineering', 205000, 32000, 237000, 57700, 2160, 6399, 3555, 0),
];

export const payrollTrend = [
  { label: 'Jun', gross: 4612000, net: 3490000 },
  { label: 'Jul', gross: 4658000, net: 3521000 },
  { label: 'Aug', gross: 4750000, net: 3594600 },
  { label: 'Sep', gross: 4792000, net: 3623800 },
  { label: 'Oct', gross: 4985000, net: 3771600 },
  { label: 'Nov', gross: 5104000, net: 3861800 },
];

export const deductionConfig = [
  { code: 'PAYE', label: 'PAYE (Pay As You Earn)', basis: 'Progressive bands — KRA', enabled: true, note: 'Placeholder rates. Engine-owned.' },
  { code: 'NSSF', label: 'NSSF', basis: 'Tier I & II contributions', enabled: true, note: 'Placeholder rates. Engine-owned.' },
  { code: 'SHA', label: 'SHA (Social Health Authority)', basis: '2.75% of gross', enabled: true, note: 'Placeholder rates. Engine-owned.' },
  { code: 'AHL', label: 'Affordable Housing Levy', basis: '1.5% employee / 1.5% employer', enabled: true, note: 'Placeholder rates. Engine-owned.' },
  { code: 'SACCO', label: 'SACCO / Staff loan', basis: 'Per employee schedule', enabled: false, note: 'Configured per employee.' },
  { code: 'WELFARE', label: 'Staff welfare', basis: 'Fixed monthly amount', enabled: true, note: 'KES 500 average.' },
];
