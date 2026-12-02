import Card from '../../../components/common/Card';
import Avatar from '../../../components/common/Avatar';
import Badge, { StatusBadge } from '../../../components/common/Badge';
import ProfilePhoto from './ProfilePhoto';

/** Name, position, status and employment type at the top of the profile. */
export default function ProfileSummaryCard({ account, record, photo }) {
  return (
    <Card className="h-fit text-center">
      {record ? <ProfilePhoto name={account?.name} photo={photo} />
        : <Avatar name={account?.name} size="xl" />}
      <h2 className="mt-3 text-[16px] font-bold text-ink">
        {record?.name || account?.name || 'Employee'}
      </h2>
      <p className="mt-1 text-[12.5px] text-ink-muted">
        {record?.position || account?.title || 'Team member'}
      </p>
      <div className="mt-3 flex justify-center gap-2">
        {record && <StatusBadge status={record.status} />}
        <Badge tone="neutral">
          {record?.employmentType || account?.role?.replace(/_/g, ' ')}
        </Badge>
      </div>
    </Card>
  );
}
