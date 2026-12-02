import { BadgeCheck, Briefcase, CalendarDays, Hash, Mail, MapPin, UserRound } from 'lucide-react';
import Card from '../../../components/common/Card';
import { dateLong } from '../../../utils/format';
import DetailList from './DetailList';

/** HR-controlled employment fields: read-only here; HR changes them. */
export default function EmploymentDetails({ record }) {
  const rows = [
    [Hash, 'Employee number', record.employeeId],
    [Mail, 'Work email', record.email],
    [Briefcase, 'Department', record.department],
    [Briefcase, 'Position', record.position],
    [UserRound, 'Manager', record.manager],
    [BadgeCheck, 'Contract', record.contractType],
    [MapPin, 'Work location', record.location],
    [CalendarDays, 'Joined', record.joiningDate ? dateLong(record.joiningDate) : null],
  ];
  return (
    <Card header={{ title: 'Employment record',
      subtitle: 'Maintained by HR. Ask HR if anything here is wrong.' }}>
      <DetailList rows={rows} />
    </Card>
  );
}
