/**
 * Narrows the HR report data to the chosen period and department. This only
 * slices and filters server results for display; nothing is recalculated.
 */
export function hrReportView(data, period, department) {
  const { headcount, attendance, payroll, runs, leave, people, growth, attendanceTrend, leaveTrend } = data;
  // Series are monthly: 'This year' shows up to 12 points, other periods 6.
  const periodMonths = period === 'This year' ? 12 : 6;
  const lastMonths = (series) => series.slice(-Math.min(periodMonths, series.length));
  const inDepartment = (rows, key) => (
    department === 'All' ? rows : rows.filter((row) => row[key] === department)
  );
  const presentCount = attendance.summary.present;
  const totalAttendance = attendance.summary.expected;
  return {
    selectedGrowth: lastMonths(growth),
    selectedAttendanceTrend: lastMonths(attendanceTrend),
    payrollTrend: lastMonths(payroll),
    selectedLeaveTrend: lastMonths(leaveTrend),
    filteredPeople: inDepartment(people, 'department'),
    filteredHeadcount: inDepartment(headcount, 'label'),
    filteredAttendance: inDepartment(attendance.records, 'department'),
    filteredLeave: inDepartment(leave, 'department'),
    departmentRates: attendance.byDepartment
      .filter((item) => department === 'All' || item.name === department)
      .map((item) => ({ label: item.name, value: item.rate })),
    presentCount,
    totalAttendance,
    rate: totalAttendance ? Math.round((presentCount / totalAttendance) * 100) : 0,
    // The latest paid run, or the newest run of any status when none is paid yet.
    latestRun: runs.find((run) => run.status === 'Paid') || runs[0],
  };
}
