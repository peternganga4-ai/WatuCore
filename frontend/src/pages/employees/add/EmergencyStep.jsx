import { Input, FieldGroup } from '../../../components/common/Input';
import SectionTitle from './SectionTitle';
import RegistrationSummary from './RegistrationSummary';

/** Step 4: emergency contact, then the summary to confirm. */
export default function EmergencyStep({ register, errors, values }) {
  return (
    <div>
      <SectionTitle title="Emergency contact" subtitle="One person we can call in an emergency." />
      <FieldGroup>
        <Input label="Contact name" placeholder="Esther Mwangi" required error={errors.emergencyName?.message}
          {...register('emergencyName')} />
        <Input label="Relationship" placeholder="Mother" required
          error={errors.emergencyRelationship?.message}
          {...register('emergencyRelationship')} />
        <Input label="Phone number" placeholder="+254 715 667 233" required
          error={errors.emergencyPhone?.message}
          {...register('emergencyPhone')} />
      </FieldGroup>

      <RegistrationSummary values={values} />
    </div>
  );
}
