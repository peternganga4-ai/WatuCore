import cn from '../../../utils/cn';

/** Two-column responsive grid of form fields. */
export function FieldGroup({ children, className }) {
  return <div className={cn('grid gap-4 sm:grid-cols-2', className)}>{children}</div>;
}
