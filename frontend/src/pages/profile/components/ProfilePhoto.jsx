import { Camera, Check, X } from 'lucide-react';
import Avatar from '../../../components/common/Avatar';
import Button from '../../../components/common/Button';

/** Photo (or initials) with change/preview controls for the record owner. */
export default function ProfilePhoto({ name, photo }) {
  const shown = photo.preview?.url || photo.url;
  return (
    <div className="flex flex-col items-center gap-2">
      {shown ? (
        <img src={shown} alt={`${name || 'Employee'} profile`}
          className="h-20 w-20 rounded-full object-cover ring-2 ring-brand-pale" />
      ) : <Avatar name={name} size="xl" />}
      {photo.preview ? (
        <div className="flex gap-2">
          <Button size="sm" icon={Check} loading={photo.busy} disabled={photo.busy}
            onClick={photo.save}>Save photo</Button>
          <Button size="sm" variant="ghost" icon={X} onClick={photo.discard}>Cancel</Button>
        </div>
      ) : (
        <label className="inline-flex cursor-pointer items-center gap-1.5 text-[12px] font-medium text-brand">
          <Camera size={14} /> Change photo
          <input type="file" accept="image/png,image/jpeg" className="sr-only"
            onChange={(e) => { photo.choose(e.target.files?.[0]); e.target.value = ''; }} />
        </label>
      )}
    </div>
  );
}
