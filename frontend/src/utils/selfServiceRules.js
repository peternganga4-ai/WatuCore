/**
 * Client-side checks that mirror the API for quick form feedback only.
 * The API repeats every check and is the authority (frontend/CLAUDE.md).
 */

export const DOCUMENT_EXTENSIONS = ['pdf', 'png', 'jpg', 'jpeg', 'docx'];
export const DOCUMENT_MAX_BYTES = 4 * 1024 * 1024 - 64 * 1024;

/** An error message for a file the API would refuse, or null. */
export function documentFileError(file, maxBytes = DOCUMENT_MAX_BYTES) {
  if (!file) return 'Choose a file to upload.';
  const extension = (file.name.split('.').pop() || '').toLowerCase();
  if (!file.name.includes('.') || !DOCUMENT_EXTENSIONS.includes(extension)) {
    return 'Only PDF, PNG, JPG and DOCX files are accepted.';
  }
  if (file.size === 0) return 'The file is empty.';
  if (file.size > maxBytes) return 'The file is larger than allowed.';
  return null;
}

export const PHOTO_MAX_BYTES = 2 * 1024 * 1024;

/** An error for a profile photo the API would refuse (PNG or JPEG, up to 2 MB), or null. */
export function photoFileError(file) {
  if (!file) return 'Choose a photo.';
  if (!['image/png', 'image/jpeg'].includes(file.type)) return 'Use a PNG or JPEG image.';
  if (file.size > PHOTO_MAX_BYTES) return 'The photo must be 2 MB or smaller.';
  return null;
}

export const CORRECTION_KINDS = {
  missed_clock_in: { label: 'Forgot to clock in', needs: ['checkIn'] },
  missed_clock_out: { label: 'Forgot to clock out', needs: ['checkOut'] },
  wrong_time: { label: 'Incorrect time recorded', needs: ['either'] },
  technical_failure: { label: 'Technical failure', needs: [] },
  incorrect_lateness: { label: 'Wrongly marked late', needs: [] },
  disputed_absence: { label: 'Disputed absence', needs: [] },
  other: { label: 'Other', needs: [] },
};

/** Field errors for a correction form, matching the API's rules. */
export function correctionErrors({ kind, checkIn, checkOut, reason }) {
  const errors = {};
  const needs = CORRECTION_KINDS[kind]?.needs;
  if (!needs) errors.kind = 'Choose what went wrong.';
  if (needs?.includes('checkIn') && !checkIn) errors.checkIn = 'Enter the time you started work.';
  if (needs?.includes('checkOut') && !checkOut) errors.checkOut = 'Enter the time you finished.';
  if (needs?.includes('either') && !checkIn && !checkOut) {
    errors.checkIn = 'Enter the correct clock-in or clock-out time.';
  }
  if (checkIn && checkOut && checkOut <= checkIn) {
    errors.checkOut = 'The clock-out time must be after the clock-in time.';
  }
  if (!reason || reason.trim().length < 5) errors.reason = 'Explain what happened.';
  return errors;
}

/** Group comments into threads: each first comment with its replies, oldest first. */
export function toThreads(comments) {
  const roots = comments.filter((c) => c.parentId == null).map((c) => ({ ...c, replies: [] }));
  const byId = new Map(roots.map((root) => [root.id, root]));
  comments.filter((c) => c.parentId != null).forEach((reply) => {
    byId.get(reply.parentId)?.replies.push(reply);
  });
  return roots;
}
