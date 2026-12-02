import { AtSign, HeartHandshake, Home, Map, Pencil, Phone } from 'lucide-react';
import Card from '../../../components/common/Card';
import Button from '../../../components/common/Button';
import DetailList from './DetailList';

/** Contact details the employee maintains themselves, with an Edit action. */
export default function ContactDetails({ record, onEdit }) {
  const emergency = record.emergency || {};
  const contact = [emergency.name, emergency.relationship && `(${emergency.relationship})`,
    emergency.phone].filter(Boolean).join(' ');
  const rows = [
    [Phone, 'Phone', record.phone],
    [AtSign, 'Personal email', record.personalEmail],
    [Home, 'Residential address', record.address],
    [Map, 'County', record.county],
    [HeartHandshake, 'Emergency contact', contact],
  ];
  return (
    <Card header={{ title: 'Contact details', subtitle: 'You can keep these up to date yourself',
      action: <Button size="sm" variant="outline" icon={Pencil} onClick={onEdit}>Edit</Button> }}>
      <DetailList rows={rows} />
    </Card>
  );
}
