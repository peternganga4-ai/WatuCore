// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { attendanceStat, emergencyContact, grossPay, latestScore, recentActivity } from './overviewFacts.js';

test('attendance rate comes from the API summary, never estimated', () => {
  const stat = attendanceStat({ rate: 66.7, daysPresent: 20, daysExpected: 30 });
  assert.equal(stat.value, '66.7%');
  assert.match(stat.hint, /20 of 30 working days/);
  for (const empty of [null, undefined, { rate: 0, daysPresent: 0, daysExpected: 0 }]) {
    assert.deepEqual(attendanceStat(empty), { value: '—', hint: 'No attendance recorded' });
  }
});

test('latest score is the most recently due scored review', () => {
  const reviews = [{ score: 3.5, due: '2026-06-30' }, { score: 4.2, due: '2026-12-31' },
    { score: null, due: '2027-01-31' }];
  assert.equal(latestScore(reviews), '4.2/5');
  assert.equal(latestScore([{ score: null, due: '2026-12-31' }]), '—');
  assert.equal(latestScore(), '—');
});

test('withheld salary is null, not Ksh 0', () => {
  assert.equal(grossPay({ name: 'No salary fields' }), null);
  assert.equal(grossPay({ basicSalary: 140000, allowances: 10000 }), 150000);
  assert.equal(grossPay({ basicSalary: 90000, allowances: null }), 90000);
});

test('emergency contact shows recorded parts only', () => {
  assert.equal(emergencyContact({ name: null, relationship: null, phone: null }), null);
  assert.equal(emergencyContact(undefined), null);
  assert.deepEqual(emergencyContact({ name: 'Jane', relationship: null, phone: '+254 000 000 001' }),
    { name: 'Jane', detail: '+254 000 000 001' });
  assert.deepEqual(emergencyContact({ name: ' ', relationship: 'Sister', phone: '+254 000' }),
    { name: 'Name not recorded', detail: 'Sister · +254 000' });
});

test('activity lists real dated events, newest first, capped', () => {
  const data = {
    attendance: [{ date: '2026-12-02', status: 'Present' }, { date: '2026-11-30', status: 'Late' }],
    leave: [{ type: 'Annual', appliedOn: '2026-12-01', status: 'Pending', decidedOn: null },
      { type: 'Sick', appliedOn: '2026-09-07', status: 'Approved', decidedOn: '2026-09-08' }],
  };
  const events = recentActivity(data);
  assert.deepEqual(events.map((e) => e.date), ['2026-12-02', '2026-12-01', '2026-11-30', '2026-09-08', '2026-09-07']);
  assert.equal(events[1].text, 'Applied for annual leave');
  assert.equal(events[3].text, 'Sick leave approved');
  assert.equal(recentActivity(data, {}, 2).length, 2);
  assert.deepEqual(recentActivity({}), []);
});

test('refused sections contribute no activity', () => {
  const data = { attendance: [{ date: '2026-12-02', status: 'Present' }],
    leave: [{ type: 'Annual', appliedOn: '2026-12-01', status: 'Pending' }] };
  assert.deepEqual(recentActivity(data, { attendance: false, leave: false }), []);
  assert.equal(recentActivity(data, { attendance: false })[0].kind, 'leave');
});
