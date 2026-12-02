import { Link } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import { useAuth } from '../../context/AuthContext';
import { useUI } from '../../context/UIContext';
import { canAccess } from '../../utils/permissions';
import { useMyRecord } from './useMyRecord';
import { useContactEdit } from './useContactEdit';
import ProfileSummaryCard from './components/ProfileSummaryCard';
import EmploymentDetails from './components/EmploymentDetails';
import ContactDetails from './components/ContactDetails';
import ContactEditModal from './components/ContactEditModal';
import ChangeRequestsCard from './components/ChangeRequestsCard';
import ChangeRequestModal from './components/ChangeRequestModal';
import { useChangeRequests } from './useChangeRequests';
import { useProfilePhoto } from './useProfilePhoto';

/** "My profile": the caller's own employment record and self-service contact details. */
export default function ProfilePage() {
  const { role } = useAuth();
  const { toast } = useUI();
  const { data, loading, error, reload } = useMyRecord();
  const editor = useContactEdit({ record: data?.record, reload, toast });
  const photo = useProfilePhoto(data?.record, toast);
  const changes = useChangeRequests({ enabled: !!data?.record, toast });
  if (loading) return <Loader label="Loading your profile…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  const { account, record } = data;
  // HR-side record screen: only for roles that can open it (the API still decides).
  const fullRecordPath = record && `/app/employees/${record.id}`;
  return (
    <div>
      <PageHeader
        title="My profile"
        description="Your employment record and the contact details you maintain."
        actions={(
          <>
            <Button variant="outline" as={Link} to="/app/change-password">Change password</Button>
            {record && canAccess(role, fullRecordPath) && (
              <Button variant="outline" as={Link} to={fullRecordPath} iconRight={ArrowRight}>
                View HR record
              </Button>
            )}
          </>
        )}
      />
      <div className="grid gap-5 lg:grid-cols-[300px_1fr]">
        <ProfileSummaryCard account={account} record={record} photo={photo} />
        {record ? (
          <div className="space-y-5">
            <EmploymentDetails record={record} />
            <ContactDetails record={record} onEdit={editor.open} />
            <ChangeRequestsCard changes={changes} />
          </div>
        ) : (
          <Card header={{ title: 'Employment record' }}>
            <p className="text-[13px] leading-relaxed text-ink-muted">
              Your account is not linked to an employee record yet. Contact HR if you think this is
              an error.
            </p>
          </Card>
        )}
      </div>
      <ContactEditModal editor={editor} />
      <ChangeRequestModal changes={changes} />
    </div>
  );
}
