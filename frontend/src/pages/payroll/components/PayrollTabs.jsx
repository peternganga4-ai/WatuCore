import Tabs from '../../../components/common/Tabs';
import { Bars } from '../../../components/charts';
import { currency } from '../../../utils/format';
import RegisterTab from './RegisterTab';
import RunsTab from './RunsTab';
import DeductionsTab from './DeductionsTab';

/** The tabbed register / runs / departments / deductions card. */
export default function PayrollTabs({ tab, setTab, data, register, filters, deptChart, viewer, toast }) {
  const runs = data?.runs || [];
  return (
    <section className="card mt-5 overflow-hidden">
      <div className="border-b border-[#F0EDF8] px-4 pt-4">
        <Tabs
          active={tab}
          onChange={setTab}
          tabs={[
            { value: 'register', label: 'Payroll register', count: register.length },
            { value: 'runs', label: 'Runs', count: runs.length },
            { value: 'departments', label: 'By department' },
            { value: 'deductions', label: 'Deduction setup' },
          ]}
        />
      </div>

      {tab === 'register' && <RegisterTab filters={filters} onOpenPayslip={viewer.openPayslip} />}
      {tab === 'runs' && <RunsTab runs={runs} register={register} toast={toast} />}
      {tab === 'departments' && (
        <div className="p-4">
          <Bars data={deptChart} dataKey="gross" xKey="label" height={320} horizontal
            formatter={(v) => currency(v)} />
        </div>
      )}
      {tab === 'deductions' && <DeductionsTab deductions={data?.deductions || []} />}
    </section>
  );
}
