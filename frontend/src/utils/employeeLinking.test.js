// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { applyEmployee, eligibleEmployees, employeeLabel } from './employeeLinking.js';

const STAFF = [
  { id: 1, name: 'Amina W', employeeNumber: 'E1', email: 'amina@example.test',
    department: 'Ops', departmentId: 4 },
  { id: 2, name: 'Brian O', employeeNumber: 'E2', email: 'Brian@Example.test',
    department: null, departmentId: null },
];

test('department managers are offered only employees with a department', () => {
  assert.deepEqual(eligibleEmployees(STAFF, { role: 'dept_manager' }).map((e) => e.id), [1]);
  assert.deepEqual(eligibleEmployees(STAFF, { role: 'employee' }).map((e) => e.id), [1, 2]);
});

test('linking an existing account offers only records with the same email', () => {
  assert.deepEqual(eligibleEmployees(STAFF, { email: 'brian@example.test' }).map((e) => e.id), [2]);
  assert.deepEqual(eligibleEmployees(STAFF, { email: 'nobody@example.test' }), []);
});

test('choosing an employee fills name and email; clearing keeps typed values', () => {
  const form = { name: 'typed', email: 'typed@example.test', role: 'employee', employeeRef: '' };
  assert.deepEqual(applyEmployee(form, STAFF[0]),
    { ...form, name: 'Amina W', email: 'amina@example.test', employeeRef: 1 });
  assert.deepEqual(applyEmployee(form, undefined), form);
});

test('labels show name, number and department when known', () => {
  assert.equal(employeeLabel(STAFF[0]), 'Amina W · E1 · Ops');
  assert.equal(employeeLabel(STAFF[1]), 'Brian O · E2');
});
