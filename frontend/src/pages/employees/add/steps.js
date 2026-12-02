import { User, Briefcase, Wallet, PhoneCall } from 'lucide-react';

/** The four onboarding steps shown in the stepper. */
export const steps = [
  { id: 1, title: 'Personal information', hint: 'Identity and contact details', icon: User },
  { id: 2, title: 'Employment details', hint: 'Role, department and start date', icon: Briefcase },
  { id: 3, title: 'Salary & benefits', hint: 'Pay structure and benefits', icon: Wallet },
  { id: 4, title: 'Emergency contact', hint: 'Who we call if something happens', icon: PhoneCall },
];
