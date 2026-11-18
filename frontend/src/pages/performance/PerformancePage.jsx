import { useState } from 'react';
import { Award, TrendingUp, Target, Download } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import StatCard from '../../components/common/StatCard';
import ChartCard from '../../components/charts/ChartCard';
import { TrendArea, Bars } from '../../components/charts';
import Button from '../../components/common/Button';
import FilterDropdown from '../../components/tables/FilterDropdown';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import useAsync from '../../hooks/useAsync';
import { performanceService } from '../../services/performance';
import { useAuth } from '../../context/AuthContext';
import { exportToCsv } from '../../utils/export';
import { dateShort } from '../../utils/format';

export default function PerformancePage() {
  const { role } = useAuth();
  const isEmployee = role === 'employee';
  const [department, setDepartment] = useState('All');
  const { data, loading, error, reload } = useAsync(async () => {
    if (isEmployee) return performanceService.mine();
    const [reviews, trend, departments] = await Promise.all([performanceService.reviews(), performanceService.trend(), performanceService.byDepartment()]);
    return { reviews, trend, departments };
  }, [role]);
  if (loading) return <Loader label="Loading performance data…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;
  if (isEmployee) {
    const { reviews, goals, history, feedback } = data;
    const scored = reviews.filter((review) => typeof review.score === 'number');
    const average = scored.length ? (scored.reduce((sum, review) => sum + review.score, 0) / scored.length).toFixed(1) : '—';
    return (
      <div>
        <PageHeader title="My performance" description="Your reviews, goals and feedback." />
        <div className="grid gap-4 sm:grid-cols-3">
          <StatCard label="My reviews" value={reviews.length} icon={Award} tone="brand" hint="Your review history" />
          <StatCard label="Average rating" value={average} suffix=" / 5" icon={TrendingUp} tone="success" hint="From completed reviews" />
          <StatCard label="My goals" value={goals.length} icon={Target} tone="warning" hint="Assigned to you" />
        </div>
        <div className="mt-5 grid gap-5 lg:grid-cols-2">
          <ChartCard title="My performance history" subtitle="Your average rating by review cycle">
            <TrendArea data={history} height={250} formatter={(value) => `${value}/5`} />
          </ChartCard>
          <section className="card p-5">
            <h2 className="mb-4 text-[15px] font-semibold text-ink">Feedback</h2>
            {feedback.length ? <div className="space-y-4">{feedback.map((item) => (
              <article key={item.id} className="border-b border-[#F0EDF8] pb-4 last:border-0 last:pb-0">
                <p className="text-[12px] font-semibold text-ink">{item.cycle} · {item.reviewer || 'Reviewer'}</p>
                <p className="mt-1 text-[12.5px] text-ink-muted">{item.feedback}</p>
              </article>
            ))}</div> : <p className="text-[13px] text-ink-muted">No feedback yet.</p>}
          </section>
        </div>
        <section className="card mt-5 p-5">
          <h2 className="mb-4 text-[15px] font-semibold text-ink">My goals</h2>
          {goals.length ? <div className="overflow-x-auto"><table className="w-full min-w-[520px] text-left text-[12.5px]"><thead><tr className="border-b border-[#ECE9F6] text-[11px] uppercase tracking-wide text-ink-muted"><th className="pb-3 pr-4">Goal</th><th className="pb-3 pr-4">Progress</th><th className="pb-3 pr-4">Status</th><th className="pb-3">Due</th></tr></thead><tbody>{goals.map((goal) => <tr key={goal.id} className="border-b border-[#F0EDF8] last:border-0"><td className="py-3 pr-4 font-semibold text-ink">{goal.title}</td><td className="py-3 pr-4 text-ink-muted">{goal.progress}%</td><td className="py-3 pr-4 text-ink-muted">{goal.status}</td><td className="py-3 text-ink-muted">{dateShort(goal.due)}</td></tr>)}</tbody></table></div> : <p className="text-[13px] text-ink-muted">No goals assigned yet.</p>}
        </section>
      </div>
    );
  }
  const departments = ['All', ...new Set(data.reviews.map((review) => review.department))];
  const reviews = department === 'All' ? data.reviews : data.reviews.filter((review) => review.department === department);
  const average = reviews.length ? (reviews.reduce((sum, review) => sum + review.score, 0) / reviews.length).toFixed(1) : '—';
  const exportReviews = () => exportToCsv('performance-reviews', reviews, [['Employee', 'name'], ['Department', 'department'], ['Review cycle', 'cycle'], ['Score', 'score'], ['Status', 'status'], ['Due', 'due']]);
  return (
    <div>
      <PageHeader title="Performance" description="Review cycles, employee ratings and team progress." actions={<><FilterDropdown label="Department" options={departments.slice(1)} value={department} onChange={setDepartment} /><Button variant="outline" icon={Download} onClick={exportReviews}>Export reviews</Button></>} />
      <div className="grid gap-4 sm:grid-cols-3"><StatCard label="Reviews" value={reviews.length} icon={Award} tone="brand" hint="In current dataset" /><StatCard label="Average rating" value={average} suffix=" / 5" icon={TrendingUp} tone="success" hint="Selected department" /><StatCard label="Awaiting review" value={reviews.filter((review) => review.status === 'Pending').length} icon={Target} tone="warning" hint="Needs manager action" /></div>
      <div className="mt-5 grid gap-5 lg:grid-cols-2">
        <ChartCard title="Performance trend" subtitle="Average rating by review cycle"><TrendArea data={data.trend} height={250} formatter={(value) => `${value}/5`} /></ChartCard>
        <ChartCard title="Department ratings" subtitle="Average score by team"><Bars data={data.departments.filter((item) => department === 'All' || item.label === department)} height={250} color="#5B2BEF" formatter={(value) => `${value}/5`} /></ChartCard>
      </div>
      <section className="card mt-5 p-5"><h2 className="mb-4 text-[15px] font-semibold text-ink">Employee reviews</h2><div className="overflow-x-auto"><table className="w-full min-w-[650px] text-left text-[12.5px]"><thead><tr className="border-b border-[#ECE9F6] text-[11px] uppercase tracking-wide text-ink-muted"><th className="pb-3 pr-4">Employee</th><th className="pb-3 pr-4">Cycle</th><th className="pb-3 pr-4">Rating</th><th className="pb-3 pr-4">Goals</th><th className="pb-3 pr-4">Reviewer</th><th className="pb-3">Due</th></tr></thead><tbody>{reviews.map((review) => <tr key={review.id} className="border-b border-[#F0EDF8] last:border-0"><td className="py-3 pr-4"><p className="font-semibold text-ink">{review.name}</p><p className="text-[11px] text-ink-muted">{review.position}</p></td><td className="py-3 pr-4 text-ink-muted">{review.cycle}</td><td className="py-3 pr-4 font-semibold text-ink">{review.score}/5</td><td className="py-3 pr-4 text-ink-muted">{review.goalsMet}/{review.goalsTotal}</td><td className="py-3 pr-4 text-ink-muted">{review.reviewer}</td><td className="py-3 text-ink-muted">{dateShort(review.due)}</td></tr>)}</tbody></table></div></section>
    </div>
  );
}
