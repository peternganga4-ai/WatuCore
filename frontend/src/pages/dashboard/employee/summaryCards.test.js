// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { leaveCard, payslipCard } from './summaryCards.js';

test('a released payslip shows its amount and period', () => {
  const card = payslipCard({ payslipStatus: 'released', nextPayslipAmount: 61234,
    payslipPeriod: 'November 2026', nextPayslip: '2026-11-28' });
  assert.match(card.value, /61,234/);
  assert.match(card.hint, /November 2026/);
});

test('unreleased payroll is a status, never a zero amount', () => {
  const expected = { pending: 'Pending', no_salary: 'Not set up', not_processed: 'Not processed' };
  for (const [payslipStatus, value] of Object.entries(expected)) {
    const card = payslipCard({ payslipStatus, nextPayslipAmount: null, payslipPeriod: 'Nov' });
    assert.equal(card.value, value);
    assert.doesNotMatch(card.value, /0/);
  }
});

test('the leave card labels the Annual balance', () => {
  assert.deepEqual(leaveCard({ leaveBalance: 21, leaveBalanceType: 'Annual' }),
    { value: 21, suffix: ' days', hint: 'Annual leave available to request' });
});

test('without an Annual type the leave card shows no figure', () => {
  assert.equal(leaveCard({ leaveBalance: null }).value, '—');
});

test('while the next run is pending, the last released payslip is still shown', () => {
  const card = payslipCard({ payslipStatus: 'pending', payslipPeriod: 'December 2026',
    lastPayslip: { period: 'November 2026', net: 103337, payDate: '2026-11-27' } });
  assert.match(card.value, /103,337/);
  assert.match(card.hint, /November 2026/);
  assert.match(card.hint, /December 2026 pending approval/);
});
