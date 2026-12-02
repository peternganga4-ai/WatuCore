import { useState } from 'react';
import { PenLine, Download } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Button from '../../components/common/Button';
import ErrorState from '../../components/common/ErrorState';
import { Loader } from '../../components/common/Spinner';
import { exportToCsv } from '../../utils/export';
import { useUI } from '../../context/UIContext';
import { useAuth } from '../../context/AuthContext';
import { useAttendanceData, useAttendanceFilters } from './useAttendanceData';
import { useClocking } from './useClocking';
import { useManualEntry } from './useManualEntry';
import AttendanceStats from './components/AttendanceStats';
import TodayPanel from './components/TodayPanel';
import AttendanceTabs from './components/AttendanceTabs';
import ManualEntryModal from './components/ManualEntryModal';
import CorrectionsPanel from './corrections/CorrectionsPanel';

const EXPORT_COLUMNS = [
  ['Employee', 'name'], ['Employee ID', 'employeeId'], ['Department', 'department'],
  ['Date', 'date'], ['Check in', 'checkIn'], ['Check out', 'checkOut'], ['Hours', 'hours'],
  ['Status', 'status'],
];

/**
 * Attendance screen. Role checks here only decide what is shown; the API
 * enforces who may add manual entries or see other people's attendance.
 */
export default function AttendancePage() {
  const { toast } = useUI();
  const { user, role } = useAuth();
  const [tab, setTab] = useState('records');
  const canManual = ['hr_manager', 'company_admin'].includes(role);
  const canViewCalendar = ['hr_manager', 'company_admin', 'dept_manager'].includes(role);

  const { overview, directory, calendarData } = useAttendanceData(role, canViewCalendar);
  const { data, loading, error, reload, setData } = overview;
  const records = data?.records || [];
  const filters = useAttendanceFilters(records);
  const clock = useClocking({ records, user, setData, toast });
  const entry = useManualEntry({ directory, setData, toast });

  const handleExport = () => {
    if (!filters.filtered.length) return toast.warning('Nothing to export with the current filters.');
    exportToCsv(`attendance-${new Date().toISOString().slice(0, 10)}`, filters.filtered, EXPORT_COLUMNS);
    toast.success(`${filters.filtered.length} attendance rows exported.`);
  };

  if (loading) return <Loader label="Loading attendance…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  const deptOptions = [...new Set(records.map((r) => r.department).filter((d) => d && d !== '—'))];

  return (
    <div>
      <PageHeader
        title="Attendance"
        description="Track who is in, who is late and who is out — with a verifiable clock-in trail."
        actions={
          <>
            {canManual && (
              <Button variant="outline" icon={PenLine} onClick={() => entry.setManualOpen(true)}>
                Manual entry
              </Button>
            )}
            <Button icon={Download} onClick={handleExport}>Export</Button>
          </>
        }
      />

      <AttendanceStats summary={data?.summary || {}} />
      <TodayPanel hourly={data?.trend || []} clock={clock} />
      <AttendanceTabs
        tab={tab}
        setTab={setTab}
        canViewCalendar={canViewCalendar}
        calendarData={calendarData}
        departments={data?.byDepartment || []}
        filters={filters}
        deptOptions={deptOptions}
        canManual={canManual}
        onManual={() => entry.setManualOpen(true)}
      />

      <CorrectionsPanel user={user} toast={toast} />
      <ManualEntryModal entry={entry} directory={directory} />
    </div>
  );
}
