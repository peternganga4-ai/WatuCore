import { useMemo, useState } from 'react';
import useAsync from '../../hooks/useAsync';
import { payrollService } from '../../services/payroll';

/**
 * Loads the payroll screen. Employees only ever request their own payslips;
 * every other role loads runs, the current register, trends and totals.
 * All figures come from the payroll engine on the server.
 */
export function usePayrollData(role) {
  return useAsync(async () => {
    if (role === 'employee') return { selfPayslips: await payrollService.myPayslips() };
    const [runs, register, trend, deductions, totals] = await Promise.all([
      payrollService.runs(),
      payrollService.register('current'),
      payrollService.trend(),
      payrollService.deductions(),
      payrollService.totals(),
    ]);
    return { runs, register, trend, deductions, totals };
  }, [role]);
}

/** Search and department filtering of the register rows (display only). */
export function useRegisterFilters(register) {
  const [query, setQuery] = useState('');
  const [deptFilter, setDeptFilter] = useState('All');

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return register.filter((r) => {
      const matchQ = !q || r.name.toLowerCase().includes(q) || r.employeeId.toLowerCase().includes(q);
      const matchD = deptFilter === 'All' || r.department === deptFilter;
      return matchQ && matchD;
    });
  }, [register, query, deptFilter]);

  const departments = useMemo(() => [...new Set(register.map((r) => r.department))], [register]);

  return { query, setQuery, deptFilter, setDeptFilter, filtered, departments };
}

/** Chart series summed from server-calculated register rows; nothing is recalculated. */
export function usePayrollCharts(register) {
  const deptChart = useMemo(() => {
    const map = {};
    register.forEach((r) => {
      map[r.department] = map[r.department] || { label: r.department, gross: 0, net: 0 };
      map[r.department].gross += r.gross;
      map[r.department].net += r.net;
    });
    return Object.values(map).sort((a, b) => b.gross - a.gross);
  }, [register]);

  const deductionChart = useMemo(() => {
    const sum = (k) => register.reduce((a, r) => a + (r[k] || 0), 0);
    return [
      { label: 'PAYE', value: sum('paye'), color: '#5B2BEF' },
      { label: 'NSSF', value: sum('nssf'), color: '#A78BFA' },
      { label: 'SHA', value: sum('sha'), color: '#241B63' },
      { label: 'Housing Levy', value: sum('ahl'), color: '#16A36A' },
      { label: 'Other', value: sum('other'), color: '#F59E0B' },
    ].filter((d) => d.value > 0);
  }, [register]);

  return { deptChart, deductionChart };
}
