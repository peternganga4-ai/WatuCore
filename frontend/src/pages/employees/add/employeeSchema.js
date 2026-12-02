import { z } from 'zod';

// Client-side validation for the onboarding wizard (usability only: the API
// validates every field again before anything is saved).

/** Fields validated by each wizard step, in step order. */
export const stepFields = [
  ['firstName', 'lastName', 'email', 'phone', 'dob', 'gender', 'nationality', 'address'],
  ['employeeId', 'departmentId', 'position', 'employmentType', 'joiningDate', 'manager', 'location'],
  ['basicSalary', 'allowances', 'salaryFrequency'],
  ['emergencyName', 'emergencyRelationship', 'emergencyPhone'],
];

const baseSchema = {
  // Step 1 — personal
  firstName: z.string().min(2, 'First name is required'),
  lastName: z.string().min(2, 'Last name is required'),
  email: z.string().min(1, 'Email is required').email('Enter a valid email address'),
  phone: z
    .string()
    .min(9, 'Enter a valid phone number')
    .regex(/^[+\d][\d\s-()]{8,}$/, 'Use digits, spaces, + or - only'),
  dob: z.string().min(1, 'Date of birth is required'),
  gender: z.string().min(1, 'Select a gender'),
  nationality: z.string().min(2, 'Nationality is required'),
  address: z.string().min(5, 'Address is required'),
  county: z.string().optional(),

  // Step 2 — employment
  employeeId: z.string().min(3, 'Employee ID is required'),
  departmentId: z.string().min(1, 'Select a department'),
  position: z.string().min(2, 'Position is required'),
  employmentType: z.string().min(1, 'Select an employment type'),
  joiningDate: z.string().min(1, 'Joining date is required'),
  manager: z.string().optional(),
  location: z.string().min(2, 'Work location is required'),

  // Step 3 — salary
  basicSalary: z.coerce.number({ invalid_type_error: 'Enter the basic salary' })
    .min(1, 'Basic salary must be greater than zero'),
  allowances: z.coerce.number().min(0, 'Allowances cannot be negative').default(0),
  benefits: z.string().optional(),
  salaryFrequency: z.string().min(1, 'Select a salary frequency'),

  // Step 4 — emergency contact
  emergencyName: z.string().min(2, 'Contact name is required'),
  emergencyRelationship: z.string().min(2, 'Relationship is required'),
  emergencyPhone: z
    .string()
    .min(9, 'Enter a valid phone number')
    .regex(/^[+\d][\d\s-()]{8,}$/, 'Use digits, spaces, + or - only'),
};

/** One schema per step, so a later step's empty fields never block "Continue". */
export const stepSchemas = stepFields.map(
  (fields) => z.object(Object.fromEntries(fields.map((k) => [k, baseSchema[k]]))),
);

export const fullSchema = z.object(baseSchema);

export const defaultValues = {
  firstName: '', lastName: '', email: '', phone: '', dob: '', gender: '', nationality: 'Kenyan',
  address: '', county: '', employeeId: '', departmentId: '', position: '', employmentType: 'Full-time',
  joiningDate: '', manager: '', location: 'Nairobi HQ', basicSalary: '', allowances: 0,
  benefits: '', salaryFrequency: 'Monthly', emergencyName: '', emergencyRelationship: '', emergencyPhone: '',
};
