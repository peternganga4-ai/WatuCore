import { useEffect, useRef, useState } from 'react';
import { adminService } from '../services/admin';
import { CLOSED, createDetailController } from '../utils/auditDetailState';

/**
 * One audit entry for the detail popup, fetched each time it is opened (never cached).
 * Only the newest request may update the popup: closing it, opening another entry
 * or leaving the page makes any reply still in flight stale. The entry is held in
 * React state only, never in storage, the URL or the console.
 */
export default function useAuditDetail() {
  const [state, setState] = useState(CLOSED);
  const controller = useRef(null);
  if (!controller.current) {
    controller.current = createDetailController((id) => adminService.auditLogDetail(id), setState);
  }

  useEffect(() => () => controller.current.dispose(), []);

  const { open, close, retry } = controller.current;
  return { state, open, close, retry };
}
