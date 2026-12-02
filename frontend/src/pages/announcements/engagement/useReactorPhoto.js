import { useEffect, useState } from 'react';
import { selfService } from '../../../services/selfService';

/**
 * A reactor's photo as a short-lived object URL. The API only sends an employee id
 * when the viewer may already open that photo; otherwise this stays null and the
 * avatar shows initials. A failed load also falls back to initials.
 */
export function useReactorPhoto(employeeId) {
  const [url, setUrl] = useState(null);
  useEffect(() => {
    if (!employeeId) return undefined;
    let objectUrl = null;
    let alive = true;
    selfService.photo(employeeId).then((blob) => {
      if (!alive) return;
      objectUrl = URL.createObjectURL(blob);
      setUrl(objectUrl);
    }).catch(() => alive && setUrl(null));
    return () => { alive = false; if (objectUrl) URL.revokeObjectURL(objectUrl); };
  }, [employeeId]);
  return url;
}
