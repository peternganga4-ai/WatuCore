import { Check, X } from 'lucide-react';

const APPROVE = 'grid h-8 w-8 place-items-center rounded-lg bg-success/10 text-success transition '
  + 'hover:bg-success hover:text-white';
const REJECT = 'grid h-8 w-8 place-items-center rounded-lg bg-danger/10 text-danger transition '
  + 'hover:bg-danger hover:text-white';

/** Approve / reject shortcuts on a pending request row. */
export default function DecisionButtons({ request, onDecide }) {
  return (
    <div className="flex justify-end gap-1.5">
      <button
        onClick={() => onDecide({ request, action: 'approve' })}
        className={APPROVE}
        title="Approve"
      >
        <Check size={15} />
      </button>
      <button
        onClick={() => onDecide({ request, action: 'reject' })}
        className={REJECT}
        title="Reject"
      >
        <X size={15} />
      </button>
    </div>
  );
}
