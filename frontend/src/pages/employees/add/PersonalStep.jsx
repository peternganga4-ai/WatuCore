import { Input, Select, Textarea, FieldGroup } from '../../../components/common/Input';
import SectionTitle from './SectionTitle';

const GENDERS = ['Male', 'Female', 'Prefer not to say'];

/** Step 1: legal name and contact details. */
export default function PersonalStep({ register, errors }) {
  return (
    <div>
      <SectionTitle title="Personal information" subtitle="Legal name and how we reach this person." />
      <FieldGroup>
        <Input label="First name" placeholder="Brian" required error={errors.firstName?.message}
          {...register('firstName')} />
        <Input label="Last name" placeholder="Otieno" required error={errors.lastName?.message}
          {...register('lastName')} />
        <Input label="Email address" type="email" placeholder="brian.otieno@company.co.ke" required
          error={errors.email?.message} {...register('email')} />
        <Input label="Phone number" placeholder="+254 712 345 678" required error={errors.phone?.message}
          {...register('phone')} />
        <Input label="Date of birth" type="date" required error={errors.dob?.message} {...register('dob')} />
        <Select label="Gender" required placeholder="Select gender" options={GENDERS}
          error={errors.gender?.message} {...register('gender')} />
        <Input label="Nationality" placeholder="Kenyan" required error={errors.nationality?.message}
          {...register('nationality')} />
        <Input label="County / region" placeholder="Nairobi" error={errors.county?.message}
          {...register('county')} />
      </FieldGroup>
      <div className="mt-4">
        <Textarea label="Residential address" rows={3} placeholder="Kileleshwa, Nairobi" required
          error={errors.address?.message} {...register('address')} />
      </div>
    </div>
  );
}
