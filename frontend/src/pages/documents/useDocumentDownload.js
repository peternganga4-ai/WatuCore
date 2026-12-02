import { useState } from 'react';
import { documentService } from '../../services/documents';
import { saveBlob } from '../../utils/saveBlob';

/** Downloads one document through the authenticated client (authorised and audited). */
export function useDocumentDownload(toast) {
  const [downloading, setDownloading] = useState(null);
  const download = async (doc) => {
    if (downloading) return;
    setDownloading(doc.id);
    try {
      saveBlob(await documentService.download(doc.id), doc.filename);
    } catch (err) {
      toast.error(err?.message || 'The document could not be downloaded.');
    } finally {
      setDownloading(null);
    }
  };
  return { downloading, download };
}
