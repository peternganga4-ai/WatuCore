import { Link } from 'react-router-dom';
import { ArrowRight, CheckCircle2, Sparkles, PlayCircle } from 'lucide-react';
import Button from '../../../components/common/Button';
import ProductPreview from './ProductPreview';
import { heroStats } from './productContent';

const TrialPoint = ({ children }) => (
  <span className="inline-flex items-center gap-1.5">
    <CheckCircle2 size={14} className="text-success" /> {children}
  </span>
);

/** Landing hero: headline, calls to action, product preview and headline numbers. */
export default function HeroSection() {
  return (
    <section className="relative overflow-hidden">
      <div
        className={'absolute inset-0 -z-10 '
          + 'bg-[radial-gradient(60%_55%_at_50%_0%,#F0ECFF_0%,#F8F7FC_60%,#F8F7FC_100%)]'}
      />
      <div className="mx-auto max-w-7xl px-5 sm:px-8 pt-14 pb-20 sm:pt-20 lg:pt-24 lg:pb-28">
        <div className="grid items-center gap-14 lg:grid-cols-2">
          <div className="animate-fade-in">
            <span
              className={'inline-flex items-center gap-2 rounded-full border border-brand-light/50 bg-white '
                + 'px-3 py-1.5 text-[11.5px] font-semibold text-brand-deep shadow-sm'}
            >
              <Sparkles size={12} className="text-brand" /> Built for Kenyan and African organisations
            </span>
            <h1
              className={'mt-6 text-[34px] leading-[1.08] font-extrabold tracking-tight text-ink '
                + 'sm:text-[46px] lg:text-[54px]'}
            >
              Build a <span className="text-brand">Productive</span> Workplace
            </h1>
            <p className="mt-5 max-w-xl text-[15px] sm:text-[16.5px] leading-relaxed text-ink-muted">
              Watucore is the HR operating system for modern teams — bring employee records,
              attendance, leave, payroll, recruitment and performance into one clean workspace that
              your HR team and your staff actually enjoy using.
            </p>
            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <Button size="lg" as={Link} to="/register" iconRight={ArrowRight}>Get Started</Button>
              <Button size="lg" variant="outline" as={Link} to="/register" icon={PlayCircle}>
                Request a Demo
              </Button>
            </div>
            <div className="mt-7 flex flex-wrap items-center gap-x-6 gap-y-2 text-[12.5px] text-ink-muted">
              <TrialPoint>14-day free trial</TrialPoint>
              <TrialPoint>No card required</TrialPoint>
              <TrialPoint>Setup in a day</TrialPoint>
            </div>
          </div>
          <ProductPreview />
        </div>

        <div className="mt-16 grid gap-6 border-t border-[#ECE9F6] pt-8 sm:grid-cols-3">
          {heroStats.map(([n, l]) => (
            <div key={l}>
              <p className="text-[26px] font-extrabold text-brand-deep leading-none">{n}</p>
              <p className="mt-1.5 text-[12.5px] text-ink-muted">{l}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
