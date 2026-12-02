import { z } from 'zod';
import { newPasswordSchema } from '../../../utils/passwordPolicy';

// Client-side checks for company sign-up (usability only: the API validates again,
// including the password policy).
export const registerSchema = z
  .object({
    company: z.string().min(2, 'Enter your company name'),
    size: z.string().min(1, 'Choose a team size'),
    industry: z.string().min(1, 'Choose an industry'),
    name: z.string().min(3, 'Enter your full name'),
    email: z.string().min(1, 'Work email is required').email('Enter a valid work email'),
    password: newPasswordSchema,
    confirm: z.string().min(1, 'Confirm your password'),
    terms: z.literal(true, { errorMap: () => ({ message: 'Please accept the terms to continue' }) }),
  })
  .refine((v) => v.password === v.confirm, { message: 'Passwords do not match', path: ['confirm'] });

export const SIZES = [
  '1–10 employees', '11–50 employees', '51–200 employees', '201–500 employees', '500+ employees',
];
export const INDUSTRIES = [
  'Technology', 'Financial services', 'Manufacturing', 'Retail & FMCG', 'Healthcare', 'Education',
  'Logistics', 'Professional services',
];
