import Tabs from '../../../components/common/Tabs';
import AttendanceCalendar from './AttendanceCalendar';
import DepartmentRates from './DepartmentRates';
import RecordsTab from './RecordsTab';

/** Daily records, the monthly calendar (permitted roles) and department rates. */
export default function AttendanceTabs({
  tab, setTab, canViewCalendar, calendarData, departments, ...records
}) {
  return (
    <section className="card mt-5 overflow-hidden">
      <div className="border-b border-[#F0EDF8] px-4 pt-4">
        <Tabs
          active={tab}
          onChange={setTab}
          tabs={[
            { value: 'records', label: 'Daily records' },
            ...(canViewCalendar ? [{ value: 'calendar', label: 'Monthly calendar' }] : []),
            { value: 'departments', label: 'By department' },
          ]}
        />
      </div>

      {tab === 'records' && <RecordsTab {...records} />}
      {tab === 'calendar' && calendarData && <AttendanceCalendar data={calendarData} />}
      {tab === 'departments' && <DepartmentRates departments={departments} />}
    </section>
  );
}
