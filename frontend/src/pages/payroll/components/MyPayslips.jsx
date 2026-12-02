import { FileText } from 'lucide-react';
import PageHeader from '../../../components/layout/PageHeader';
import Button from '../../../components/common/Button';
import { currency, dateShort } from '../../../utils/format';
import SelfPayslipModal from './SelfPayslipModal';

/** The employee view of payroll: their own payslip history only. */
export default function MyPayslips({ slips, viewer }) {
  return (
    <div>
      <PageHeader
        title="My payslips"
        description="View your payroll history and download a copy of each payslip."
      />
      <section className="card divide-y divide-[#F0EDF8]">
        {slips.length ? slips.map((slip) => (
          <div key={slip.id} className="flex flex-wrap items-center gap-4 px-5 py-4">
            <div className="min-w-0 flex-1">
              <p className="text-[13px] font-semibold text-ink">{slip.period}</p>
              <p className="text-[11.5px] text-ink-muted">
                {slip.payDate ? 'Paid ' + dateShort(slip.payDate) : slip.status || 'Payslip available'}
              </p>
            </div>
            <div className="text-right">
              <p className="text-[10.5px] uppercase tracking-wide text-ink-muted">Net pay</p>
              <p className="font-semibold tabular-nums text-ink">{currency(slip.net)}</p>
            </div>
            <Button size="sm" variant="outline" icon={FileText} onClick={() => viewer.openSelfPayslip(slip)}>
              View payslip
            </Button>
          </div>
        )) : <div className="p-8 text-center text-[13px] text-ink-muted">No payslips are available yet.</div>}
      </section>
      <SelfPayslipModal viewer={viewer} />
    </div>
  );
}
