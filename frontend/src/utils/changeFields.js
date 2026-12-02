// Labels for the HR-controlled fields an employee may ask to change. The list of
// allowed fields itself comes from the API (GET /profile-change-requests/fields).

export const CHANGE_FIELD_LABELS = {
  firstName: 'First name', lastName: 'Last name', dob: 'Date of birth', gender: 'Gender',
  nationality: 'Nationality', nationalId: 'National ID number', kraPin: 'KRA PIN',
  nssfNumber: 'NSSF number', shaNumber: 'SHA number', bankName: 'Bank name',
  bankAccount: 'Bank account number',
};

export const CHANGE_TONES = {
  Pending: 'warning', Approved: 'success', Rejected: 'danger', Cancelled: 'neutral',
};

export const fieldLabel = (field) => CHANGE_FIELD_LABELS[field] || field;

/** Input type for a requested value: dates use a date picker, the rest plain text. */
export const fieldInputType = (field) => (field === 'dob' ? 'date' : 'text');
