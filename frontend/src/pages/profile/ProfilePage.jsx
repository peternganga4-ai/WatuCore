import { Link } from 'react-router-dom';
import { ArrowRight, Briefcase, CalendarDays, Mail, MapPin, Phone } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Card from '../../components/common/Card';
import Avatar from '../../components/common/Avatar';
import Badge, { StatusBadge } from '../../components/common/Badge';
import Button from '../../components/common/Button';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import useAsync from '../../hooks/useAsync';
import { authService } from '../../services/auth';
import { dateLong } from '../../utils/format';

export default function ProfilePage() {
  const { data, loading, error, reload } = useAsync(() => authService.me(), []);
  if (loading) return <Loader label="Loading your profile…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;
  const user = data;
  const employee = data.employee;
  return (
    <div>
      <PageHeader title="My profile" description="Your personal and employment information." actions={employee && <Button variant="outline" as={Link} to={`/app/employees/${employee.id}`} iconRight={ArrowRight}>View full record</Button>} />
      <div className="grid gap-5 lg:grid-cols-[300px_1fr]">
        <Card className="h-fit text-center"><Avatar name={user?.name} size="xl" /><h2 className="mt-3 text-[16px] font-bold text-ink">{employee?.name || user?.name || 'Employee'}</h2><p className="mt-1 text-[12.5px] text-ink-muted">{employee?.position || user?.title || 'Team member'}</p><div className="mt-3 flex justify-center gap-2">{employee && <StatusBadge status={employee.status} />}<Badge tone="neutral">{employee?.employmentType || user?.role?.replace(/_/g, ' ')}</Badge></div></Card>
        <Card header={{ title: 'Employment information', subtitle: 'Details associated with your employee record' }}>
          {employee ? <dl className="grid gap-x-8 gap-y-5 sm:grid-cols-2">{[[Mail, 'Email', employee.email], [Phone, 'Phone', employee.phone], [Briefcase, 'Department', employee.department], [Briefcase, 'Position', employee.position], [MapPin, 'Location', employee.location], [CalendarDays, 'Joined', dateLong(employee.joiningDate)]].map(([Icon, label, value]) => <div key={label}><dt className="flex items-center gap-1.5 text-[11px] uppercase tracking-wide text-ink-muted"><Icon size={12} />{label}</dt><dd className="mt-1 text-[13px] font-medium text-ink">{value || '—'}</dd></div>)}</dl> : <p className="text-[13px] leading-relaxed text-ink-muted">Your account is not linked to an employee record yet. Contact HR if you think this is an error.</p>}
        </Card>
      </div>
    </div>
  );
}
