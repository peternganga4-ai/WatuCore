import { useMemo, useState } from 'react';
import { Briefcase, Users, UserCheck, Download } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import StatCard from '../../components/common/StatCard';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Badge, { StatusBadge } from '../../components/common/Badge';
import FilterDropdown from '../../components/tables/FilterDropdown';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import useAsync from '../../hooks/useAsync';
import { recruitmentService } from '../../services/recruitment';
import { exportToCsv } from '../../utils/export';
import { dateShort } from '../../utils/format';

export default function RecruitmentPage() {
  const [department, setDepartment] = useState('All');
  const { data, loading, error, reload } = useAsync(async () => {
    const [jobs, candidates, interviews] = await Promise.all([recruitmentService.jobs(), recruitmentService.applications(), recruitmentService.interviews()]);
    return { jobs, candidates, interviews };
  }, []);
  const departments = useMemo(() => ['All', ...new Set((data?.jobs || []).map((job) => job.department))], [data]);
  if (loading) return <Loader label="Loading recruitment…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;
  const jobs = department === 'All' ? data.jobs : data.jobs.filter((job) => job.department === department);
  const jobIds = new Set(jobs.map((job) => job.id));
  const candidates = data.candidates.filter((candidate) => jobIds.has(candidate.jobId));
  const exportCandidates = () => exportToCsv('recruitment-candidates', candidates, [['Name', 'name'], ['Email', 'email'], ['Role', 'jobTitle'], ['Stage', 'stage'], ['Applied', 'applied'], ['Score', 'score']]);
  return (
    <div>
      <PageHeader title="Recruitment" description="Track open roles, candidates and upcoming interviews." actions={<><FilterDropdown label="Department" options={departments.slice(1)} value={department} onChange={setDepartment} /><Button variant="outline" icon={Download} onClick={exportCandidates}>Export candidates</Button></>} />
      <div className="grid gap-4 sm:grid-cols-3">
        <StatCard label="Open roles" value={jobs.filter((job) => job.status === 'Open').length} icon={Briefcase} tone="brand" hint={`${jobs.length} total roles`} />
        <StatCard label="Candidates" value={candidates.length} icon={Users} tone="info" hint="Across selected roles" />
        <StatCard label="Hires" value={candidates.filter((candidate) => candidate.stage === 'Hired').length} icon={UserCheck} tone="success" hint={`${data.interviews.filter((interview) => interview.status === 'Scheduled').length} upcoming interviews`} />
      </div>
      <Card className="mt-5" header={{ title: 'Job openings', subtitle: 'Role status and candidate pipeline' }}>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[680px] text-left text-[12.5px]"><thead><tr className="border-b border-[#ECE9F6] text-[11px] uppercase tracking-wide text-ink-muted"><th className="pb-3 pr-4">Position</th><th className="pb-3 pr-4">Department</th><th className="pb-3 pr-4">Deadline</th><th className="pb-3 pr-4">Candidates</th><th className="pb-3">Status</th></tr></thead><tbody>{jobs.map((job) => <tr key={job.id} className="border-b border-[#F0EDF8] last:border-0"><td className="py-3 pr-4"><p className="font-semibold text-ink">{job.title}</p><p className="mt-0.5 text-[11px] text-ink-muted">{job.location} · {job.type}</p></td><td className="py-3 pr-4 text-ink-muted">{job.department}</td><td className="py-3 pr-4 text-ink-muted">{dateShort(job.deadline)}</td><td className="py-3 pr-4 text-ink">{job.applications}</td><td className="py-3"><StatusBadge status={job.status} /></td></tr>)}</tbody></table>
        </div>
      </Card>
      <Card className="mt-5" header={{ title: 'Candidate pipeline', subtitle: 'Current applications and review stage', action: <Badge tone="brand">{candidates.length} candidates</Badge> }}>
        <ul className="divide-y divide-[#F0EDF8]">{candidates.map((candidate) => <li key={candidate.id} className="flex flex-wrap items-center gap-3 py-3 first:pt-0 last:pb-0"><div className="min-w-0 flex-1"><p className="text-[13px] font-semibold text-ink">{candidate.name}</p><p className="text-[11.5px] text-ink-muted">{candidate.jobTitle} · Applied {dateShort(candidate.applied)}</p></div><span className="text-[12px] text-ink-muted">{candidate.score ? `${candidate.score}/5` : 'Not scored'}</span><StatusBadge status={candidate.stage} /></li>)}</ul>
      </Card>
    </div>
  );
}
