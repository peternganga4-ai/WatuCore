import { useEffect, useState } from 'react';
import { selfService } from '../../services/selfService';
import { photoFileError } from '../../utils/selfServiceRules';

/**
 * The record's profile photo as a short-lived object URL (fetched through the
 * authenticated client; photos have no public URL), plus upload with preview.
 */
export function useProfilePhoto(record, toast) {
  const [url, setUrl] = useState(null);
  const [preview, setPreview] = useState(null); // { file, url } awaiting confirmation
  const [busy, setBusy] = useState(false);
  const [version, setVersion] = useState(0);

  useEffect(() => {
    if (!record?.hasPhoto && version === 0) return undefined;
    let objectUrl = null;
    let alive = true;
    selfService.photo(record.id).then((blob) => {
      if (!alive) return;
      objectUrl = URL.createObjectURL(blob);
      setUrl(objectUrl);
    }).catch(() => alive && setUrl(null));
    return () => { alive = false; if (objectUrl) URL.revokeObjectURL(objectUrl); };
  }, [record?.id, record?.hasPhoto, version]);

  const choose = (file) => {
    const error = photoFileError(file);
    if (error) return toast.error(error);
    setPreview({ file, url: URL.createObjectURL(file) });
  };
  const discard = () => { if (preview) URL.revokeObjectURL(preview.url); setPreview(null); };
  const save = async () => {
    if (!preview || busy) return;
    setBusy(true);
    try {
      await selfService.setPhoto(record.id, preview.file);
      toast.success('Profile photo updated.');
      discard();
      setVersion((v) => v + 1);
    } catch (err) {
      toast.error(err?.message || 'The photo could not be saved.');
    } finally {
      setBusy(false);
    }
  };
  return { url, preview, busy, choose, discard, save };
}
