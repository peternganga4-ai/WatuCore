import { Link } from 'react-router-dom';
import { ArrowRight, Clock } from 'lucide-react';
import Button from '../../../components/common/Button';

const ON_DARK = '!border-white/25 !bg-white/5 !text-white hover:!bg-white/10';

/** Closing call to action on the deep violet band. */
export default function CallToAction() {
  return (
    <section className="bg-brand-deep border-t border-white/10">
      <div className="mx-auto max-w-7xl px-5 sm:px-8 py-16 text-center">
        <h2 className="text-[26px] sm:text-[32px] font-bold tracking-tight text-white leading-tight">
          Ready to give your HR team its afternoons back?
        </h2>
        <p className="mx-auto mt-3 max-w-xl text-[14px] text-white/60">
          Start a 14-day trial, or book 30 minutes with our team and we will map your current process
          to Watucore.
        </p>
        <div className="mt-7 flex flex-col justify-center gap-3 sm:flex-row">
          <Button size="lg" as={Link} to="/register" iconRight={ArrowRight}>Get Started</Button>
          <Button size="lg" variant="outline" as={Link} to="/register" className={ON_DARK}>
            Request a Demo
          </Button>
        </div>
        <p className="mt-5 inline-flex items-center gap-1.5 text-[11.5px] text-white/40">
          <Clock size={12} /> Average onboarding for a 100-person company: under a week
        </p>
      </div>
    </section>
  );
}
