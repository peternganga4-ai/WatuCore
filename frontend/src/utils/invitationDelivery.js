/**
 * Shows the API's invitation delivery outcome. Only delivery "sent" means an
 * email left the server; "logged" means email is not configured and the link
 * is only in the server log, so it is shown as a warning, never as success.
 */
export function announceDelivery(toast, result, recipient) {
  if (result?.delivery === 'sent') {
    return toast.success(result.message || `Invitation emailed to ${recipient}.`);
  }
  return toast.warning(result?.message || `The invitation for ${recipient} was not emailed.`,
    'Email not sent');
}
