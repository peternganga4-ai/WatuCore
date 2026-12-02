import { z } from 'zod';

/**
 * Password policy for forms that create or change a password.
 *
 * Mirrors backend/app/core/password_policy.py so users see problems before
 * submitting. This is for usability only: the backend enforces the policy.
 * Never use it on the login form, where older passwords must keep working.
 */
export const MIN_PASSWORD_LENGTH = 8;

// bcrypt only uses 72 bytes, so longer passwords are rejected, never truncated.
// Counted in UTF-8 bytes: accented letters take 2 bytes and most emoji take 4.
export const MAX_PASSWORD_BYTES = 72;

// Short enough to fit the half-width password field on the registration form.
export const PASSWORD_HINT = '8+, A–Z, symbol';

const byteLength = (value) => new TextEncoder().encode(value).length;

// Anything that is not a letter, digit or whitespace counts as special (same rule as the backend).
const SPECIAL_CHARACTER = /[^\p{L}\p{N}\s]/u;

export const newPasswordSchema = z
  .string()
  .min(MIN_PASSWORD_LENGTH, `Use at least ${MIN_PASSWORD_LENGTH} characters`)
  .refine((value) => byteLength(value) <= MAX_PASSWORD_BYTES, {
    message: 'This password is too long. Accented letters and emoji count as more than one character',
  })
  .refine((value) => /[A-Z]/.test(value), 'Include at least one uppercase letter (A–Z)')
  .refine((value) => SPECIAL_CHARACTER.test(value), {
    message: 'Include at least one special character, such as ! @ # $ % ^ & *',
  });

/** Returns the first broken rule's message, or null when the password is acceptable. */
export function passwordPolicyError(value) {
  const result = newPasswordSchema.safeParse(value ?? '');
  return result.success ? null : result.error.issues[0].message;
}
