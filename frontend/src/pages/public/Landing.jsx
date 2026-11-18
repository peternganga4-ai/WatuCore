import { Link } from 'react-router-dom';
import {
  ArrowRight, CheckCircle2, ShieldCheck, Users, CalendarCheck, CalendarOff, Wallet,
  UserPlus, Target, BarChart3, Bell, Lock, Server, FileKey, Building2, Quote,
  Sparkles, Star, PlayCircle, Clock,
} from 'lucide-react';
import Button from '../../components/common/Button';
import Badge from '../../components/common/Badge';

const modules = [
  { icon: Users, name: 'Employee Management', body: 'A single staff record with documents, contracts and org structure.' },
  { icon: CalendarCheck, name: 'Attendance', body: 'Clock-in/out, biometric sync, QR kiosk and exceptions.' },
  { icon: CalendarOff, name: 'Leave', body: 'Entitlements, balances and multi-level approvals.' },
  { icon: Wallet, name: 'Payroll', body: 'Runs, payslips, allowances and statutory deductions.' },
  { icon: UserPlus, name: 'Recruitment', body: 'Job postings, candidate pipeline and interview scheduling.' },
  { icon: Target, name: 'Performance', body: 'Goals, reviews, ratings and department scorecards.' },
  { icon: BarChart3, name: 'Reports', body: 'Workforce, attendance, payroll and leave analytics.' },
  { icon: Bell, name: 'Notifications', body: 'Leave, payroll, performance and announcement alerts.' },
];

const benefits = [
  { title: 'Cut payroll prep from days to hours', body: 'One register feeds every payslip, every statutory line and every export — with allowances and deductions reconciled in one place.' },
  { title: 'Stop losing leave and attendance data', body: 'Balances recalculate automatically after every approval, and exceptions are flagged the same day they happen.' },
  { title: 'Give managers real visibility', body: 'Department heads see only their people, and see them clearly: headcount, attendance, goals and review status.' },
];

const security = [
  { icon: Lock, title: 'Role-based access control', body: 'Six built-in roles — Super Admin, Company Admin, HR Manager, Department Manager, Payroll Officer and Employee.' },
  { icon: FileKey, title: 'Audit trail on every change', body: 'Who changed what, from which IP and when. Designed for Data Protection Act 2019 accountability.' },
  { icon: Server, title: 'Tenant isolation by design', body: 'Every record is scoped to an organisation. Company data never crosses tenant boundaries.' },
  { icon: ShieldCheck, title: 'Session and password policy', body: 'Configurable password rules, session timeouts and two-factor authentication settings.' },
];

const plans = [
  {
    name: 'Starter', price: 150, unit: 'per employee / month',
    blurb: 'For small teams getting off spreadsheets.',
    features: ['Up to 25 employees', 'Employee records & directory', 'Attendance & leave', 'Basic reports', 'Email support'],
  },
  {
    name: 'Growth', price: 280, unit: 'per employee / month', popular: true,
    blurb: 'For growing companies running real HR operations.',
    features: ['Up to 150 employees', 'Everything in Starter', 'Payroll with statutory deductions', 'Recruitment pipeline', 'Performance reviews', 'Priority support'],
  },
  {
    name: 'Enterprise', price: null, unit: 'custom pricing',
    blurb: 'For multi-branch and multi-entity organisations.',
    features: ['Unlimited employees', 'Everything in Growth', 'Multi-branch & departments', 'Biometric integrations', 'Custom reports', 'Dedicated success manager'],
  },
];

const testimonials = [
  { quote: 'Payslips used to take our finance team four days a month. We now close payroll in an afternoon, and staff get their payslips on their phone.', name: 'Naomi Kariuki', role: 'Finance Director, Savanna Tech Group', initials: 'NK' },
  { quote: 'Leave requests were living in three different WhatsApp groups. Now everything is approved in one place and balances are never wrong.', name: 'Amina Wanjiru', role: 'Head of People, Savanna Tech Group', initials: 'AW' },
  { quote: 'As a branch manager I only see my own team. That focus is exactly what I needed — I approve leave in minutes instead of chasing head office.', name: 'Samuel Kiprono', role: 'Sales Manager, Eldoret Branch', initials: 'SK' },
];

export default function Landing() {
  return (
    <div>
      {/* HERO */}
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 -z-10 bg-[radial-gradient(60%_55%_at_50%_0%,#F0ECFF_0%,#F8F7FC_60%,#F8F7FC_100%)]" />
        <div className="mx-auto max-w-7xl px-5 sm:px-8 pt-14 pb-20 sm:pt-20 lg:pt-24 lg:pb-28">
          <div className="grid items-center gap-14 lg:grid-cols-2">
            <div className="animate-fade-in">
              <span className="inline-flex items-center gap-2 rounded-full border border-brand-light/50 bg-white px-3 py-1.5 text-[11.5px] font-semibold text-brand-deep shadow-sm">
                <Sparkles size={12} className="text-brand" /> Built for Kenyan and African organisations
              </span>
              <h1 className="mt-6 text-[34px] leading-[1.08] font-extrabold tracking-tight text-ink sm:text-[46px] lg:text-[54px]">
                Build a <span className="text-brand">Productive</span> Workplace
              </h1>
              <p className="mt-5 max-w-xl text-[15px] sm:text-[16.5px] leading-relaxed text-ink-muted">
                PeopleCore is the HR operating system for modern teams — bring employee records,
                attendance, leave, payroll, recruitment and performance into one clean workspace that
                your HR team and your staff actually enjoy using.
              </p>
              <div className="mt-8 flex flex-col gap-3 sm:flex-row">
                <Button size="lg" as={Link} to="/register" iconRight={ArrowRight}>Get Started</Button>
                <Button size="lg" variant="outline" as={Link} to="/register" icon={PlayCircle}>Request a Demo</Button>
              </div>
              <div className="mt-7 flex flex-wrap items-center gap-x-6 gap-y-2 text-[12.5px] text-ink-muted">
                <span className="inline-flex items-center gap-1.5"><CheckCircle2 size={14} className="text-success" /> 14-day free trial</span>
                <span className="inline-flex items-center gap-1.5"><CheckCircle2 size={14} className="text-success" /> No card required</span>
                <span className="inline-flex items-center gap-1.5"><CheckCircle2 size={14} className="text-success" /> Setup in a day</span>
              </div>
            </div>

            {/* Product preview */}
            <div className="relative animate-fade-in">
              <div className="absolute -inset-4 -z-10 rounded-[28px] bg-brand/10 blur-2xl" aria-hidden="true" />
              <div className="overflow-hidden rounded-2xl border border-[#ECE9F6] bg-white shadow-pop">
                <div className="flex items-center gap-1.5 border-b border-[#F0EDF8] bg-[#FBFAFE] px-4 py-2.5">
                  <span className="h-2.5 w-2.5 rounded-full bg-[#E6E2F3]" />
                  <span className="h-2.5 w-2.5 rounded-full bg-[#E6E2F3]" />
                  <span className="h-2.5 w-2.5 rounded-full bg-[#E6E2F3]" />
                  <span className="ml-3 rounded-md bg-white px-2 py-1 text-[10px] text-ink-muted border border-[#ECE9F6]">app.peoplecore.io/app/dashboard</span>
                </div>
                <div className="flex">
                  <div className="hidden w-[122px] shrink-0 bg-brand-deep p-3 sm:block">
                    <div className="flex items-center gap-1.5 text-white">
                      <span className="grid h-5 w-5 place-items-center rounded bg-brand text-[8px] font-bold">PC</span>
                      <span className="text-[10px] font-bold">PeopleCore</span>
                    </div>
                    <div className="mt-4 space-y-1">
                      {['Dashboard', 'Employees', 'Attendance', 'Leave', 'Payroll', 'Reports'].map((n, i) => (
                        <div key={n} className={`rounded px-2 py-1.5 text-[9px] ${i === 0 ? 'bg-white font-semibold text-brand-deep' : 'text-white/55'}`}>{n}</div>
                      ))}
                    </div>
                  </div>
                  <div className="flex-1 bg-surface p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-[10px] text-ink-muted">Karibu, Amina</p>
                        <p className="text-[13px] font-bold text-ink">HR Dashboard</p>
                      </div>
                      <span className="rounded-full bg-white px-2 py-1 text-[8.5px] font-semibold text-ink-muted border border-[#ECE9F6]">Nov 2026</span>
                    </div>
                    <div className="mt-3 grid grid-cols-2 gap-2">
                      {[['Total employees', '22', '+4.8%'], ['Attendance rate', '95.2%', '+1.1%'], ['Pending leave', '5', '−2'], ['Monthly payroll', 'KES 5.1M', '+2.4%']].map(([label, val, delta]) => (
                        <div key={label} className="rounded-lg bg-white p-2.5 border border-[#ECE9F6]">
                          <p className="text-[8px] text-ink-muted">{label}</p>
                          <p className="text-[13px] font-bold text-ink mt-0.5">{val}</p>
                          <p className="text-[8px] font-semibold text-success">{delta}</p>
                        </div>
                      ))}
                    </div>
                    <div className="mt-2 rounded-lg bg-white p-3 border border-[#ECE9F6]">
                      <p className="text-[8.5px] font-semibold text-ink">Attendance trend</p>
                      <svg viewBox="0 0 240 54" className="mt-1.5 w-full" aria-hidden="true">
                        <defs>
                          <linearGradient id="hero-grad" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="0%" stopColor="#5B2BEF" stopOpacity=".28" />
                            <stop offset="100%" stopColor="#5B2BEF" stopOpacity="0" />
                          </linearGradient>
                        </defs>
                        <path d="M0,40 L40,34 L80,36 L120,24 L160,20 L200,14 L240,18 L240,54 L0,54 Z" fill="url(#hero-grad)" />
                        <path d="M0,40 L40,34 L80,36 L120,24 L160,20 L200,14 L240,18" fill="none" stroke="#5B2BEF" strokeWidth="2" />
                      </svg>
                      <div className="mt-1 flex justify-between text-[7px] text-ink-muted">
                        {['Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov'].map((m) => <span key={m}>{m}</span>)}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              <div className="absolute -bottom-5 -left-3 hidden sm:flex items-center gap-2 rounded-xl border border-[#ECE9F6] bg-white px-3 py-2 shadow-pop">
                <span className="grid h-7 w-7 place-items-center rounded-lg bg-success/10 text-success"><CheckCircle2 size={14} /></span>
                <span>
                  <span className="block text-[10.5px] font-semibold text-ink">Payroll approved</span>
                  <span className="block text-[9px] text-ink-muted">22 employees · KES 5.1M</span>
                </span>
              </div>
            </div>
          </div>

          <div className="mt-16 grid gap-6 border-t border-[#ECE9F6] pt-8 sm:grid-cols-3">
            {[['10', 'HR modules in one platform'], ['6', 'Built-in role profiles'], ['1', 'Source of truth for people data']].map(([n, l]) => (
              <div key={l}>
                <p className="text-[26px] font-extrabold text-brand-deep leading-none">{n}</p>
                <p className="mt-1.5 text-[12.5px] text-ink-muted">{l}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* FEATURES */}
      <section id="features" className="scroll-mt-24 border-t border-[#ECE9F6] bg-white">
        <div className="mx-auto max-w-7xl px-5 sm:px-8 py-20">
          <div className="max-w-2xl">
            <p className="text-[11.5px] font-bold uppercase tracking-[0.16em] text-brand">Features</p>
            <h2 className="mt-3 text-[28px] sm:text-[34px] font-bold tracking-tight text-ink leading-tight">
              Everything your HR team does, without the spreadsheets
            </h2>
            <p className="mt-3 text-[14.5px] text-ink-muted">
              Replace the ten tools and trackers you are patching together today with one workspace
              that shares a single employee record across every module.
            </p>
          </div>
          <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {[['One employee record', 'Every module reads and writes the same employee profile, so a promotion updates payroll, attendance and reporting at once.'], ['Real-time dashboard', 'Headcount, attendance rate, pending approvals and payroll value in one view the moment you sign in.'], ['Approvals that move', 'Leave, payroll and requisitions route to the right approver by role and department — with a full decision history.'], ['Export-ready reporting', 'Board packs, audit requests and statutory returns generated from live data rather than rebuilt in Excel.'], ['Mobile-first self service', 'Staff check attendance, request leave and download payslips from their phone.'], ['Configurable to your org', 'Leave types, pay items, departments, job grades and permissions all configured per company.']].map(([title, body]) => (
              <div key={title} className="rounded-2xl border border-[#ECE9F6] bg-surface p-5 transition hover:border-brand-light/60 hover:shadow-card">
                <div className="grid h-9 w-9 place-items-center rounded-lg bg-brand text-white"><CheckCircle2 size={16} /></div>
                <h3 className="mt-3.5 text-[14.5px] font-semibold text-ink">{title}</h3>
                <p className="mt-1.5 text-[13px] leading-relaxed text-ink-muted">{body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* MODULES */}
      <section id="modules" className="scroll-mt-24 bg-surface border-t border-[#ECE9F6]">
        <div className="mx-auto max-w-7xl px-5 sm:px-8 py-20">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
            <div className="max-w-2xl">
              <p className="text-[11.5px] font-bold uppercase tracking-[0.16em] text-brand">Modules</p>
              <h2 className="mt-3 text-[28px] sm:text-[34px] font-bold tracking-tight text-ink leading-tight">
                Ten modules. One platform.
              </h2>
              <p className="mt-3 text-[14.5px] text-ink-muted">
                Switch modules on as you grow — no migrations, no duplicate records, no second login.
              </p>
            </div>
            <Badge tone="brand" dot>All modules included in Growth</Badge>
          </div>
          <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {modules.map((m) => (
              <div key={m.name} className="group rounded-2xl border border-[#ECE9F6] bg-white p-5 transition hover:-translate-y-0.5 hover:shadow-card">
                <div className="grid h-10 w-10 place-items-center rounded-xl bg-brand-pale text-brand transition group-hover:bg-brand group-hover:text-white">
                  <m.icon size={18} />
                </div>
                <h3 className="mt-3.5 text-[14px] font-semibold text-ink">{m.name}</h3>
                <p className="mt-1.5 text-[12.5px] leading-relaxed text-ink-muted">{m.body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* BENEFITS */}
      <section id="benefits" className="scroll-mt-24 bg-white border-t border-[#ECE9F6]">
        <div className="mx-auto max-w-7xl px-5 sm:px-8 py-20 grid gap-12 lg:grid-cols-2 lg:items-center">
          <div>
            <p className="text-[11.5px] font-bold uppercase tracking-[0.16em] text-brand">Benefits</p>
            <h2 className="mt-3 text-[28px] sm:text-[34px] font-bold tracking-tight text-ink leading-tight">
              Built around the way HR work actually happens
            </h2>
            <div className="mt-8 space-y-6">
              {benefits.map((b, i) => (
                <div key={b.title} className="flex gap-4">
                  <span className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-brand-deep text-[12px] font-bold text-white">{i + 1}</span>
                  <div>
                    <h3 className="text-[14.5px] font-semibold text-ink">{b.title}</h3>
                    <p className="mt-1 text-[13px] leading-relaxed text-ink-muted">{b.body}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
          <div className="rounded-2xl border border-[#ECE9F6] bg-surface p-6 sm:p-8">
            <p className="text-[11.5px] font-bold uppercase tracking-[0.16em] text-ink-muted">Month-end, before and after</p>
            <div className="mt-5 space-y-4">
              {[['Payroll preparation', '4 days', '4 hours'], ['Payslip distribution', 'Manual, by email', 'Automatic, in-app'], ['Leave balance reconciliation', 'Spreadsheet', 'Recalculated instantly'], ['Statutory schedule prep', 'Rebuilt each month', 'Generated in one click']].map(([task, before, after]) => (
                <div key={task} className="rounded-xl bg-white p-3.5 border border-[#ECE9F6]">
                  <p className="text-[12.5px] font-semibold text-ink">{task}</p>
                  <div className="mt-2 flex flex-wrap items-center gap-2 text-[11.5px]">
                    <span className="rounded-md bg-danger/10 px-2 py-1 text-danger line-through">{before}</span>
                    <ArrowRight size={12} className="text-ink-muted" />
                    <span className="rounded-md bg-success/10 px-2 py-1 font-semibold text-success">{after}</span>
                  </div>
                </div>
              ))}
            </div>
            <p className="mt-4 text-[11px] leading-snug text-ink-muted">
              Illustrative workflow comparison based on typical manual HR processes — not a measured
              benchmark. Your results depend on headcount and configurations.
            </p>
          </div>
        </div>
      </section>

      {/* SECURITY */}
      <section id="security" className="scroll-mt-24 bg-brand-deep text-white">
        <div className="mx-auto max-w-7xl px-5 sm:px-8 py-20">
          <div className="max-w-2xl">
            <p className="text-[11.5px] font-bold uppercase tracking-[0.16em] text-brand-light">Security</p>
            <h2 className="mt-3 text-[28px] sm:text-[34px] font-bold tracking-tight leading-tight">
              People data is sensitive. We treat it that way.
            </h2>
            <p className="mt-3 text-[14.5px] leading-relaxed text-white/60">
              Salaries, medical information and identity documents demand more than a login form.
              Access is scoped, changes are logged, and tenants are isolated by design.
            </p>
          </div>
          <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {security.map((s) => (
              <div key={s.title} className="rounded-2xl border border-white/10 bg-white/[0.05] p-5">
                <div className="grid h-9 w-9 place-items-center rounded-lg bg-brand-light/20 text-brand-light"><s.icon size={16} /></div>
                <h3 className="mt-3.5 text-[13.5px] font-semibold">{s.title}</h3>
                <p className="mt-1.5 text-[12.5px] leading-relaxed text-white/55">{s.body}</p>
              </div>
            ))}
          </div>
          <p className="mt-8 flex items-start gap-2 text-[11.5px] leading-snug text-white/40">
            <ShieldCheck size={13} className="mt-0.5 shrink-0" />
            Certification status: controls described here are product design commitments. Formal ISO 27001
            certification and Data Processor registration are pending — ask our team for the current status
            before relying on them in procurement.
          </p>
        </div>
      </section>

      {/* PRICING */}
      <section id="pricing" className="scroll-mt-24 bg-surface border-t border-[#ECE9F6]">
        <div className="mx-auto max-w-7xl px-5 sm:px-8 py-20">
          <div className="mx-auto max-w-2xl text-center">
            <p className="text-[11.5px] font-bold uppercase tracking-[0.16em] text-brand">Pricing</p>
            <h2 className="mt-3 text-[28px] sm:text-[34px] font-bold tracking-tight text-ink leading-tight">
              Straightforward pricing per employee
            </h2>
            <p className="mt-3 text-[14.5px] text-ink-muted">
              Billed monthly in Kenyan shillings. Annual billing saves two months. All prices exclude VAT.
            </p>
          </div>
          <div className="mt-10 grid gap-5 lg:grid-cols-3">
            {plans.map((p) => (
              <div
                key={p.name}
                className={`relative rounded-2xl border bg-white p-6 transition ${p.popular ? 'border-brand shadow-pop lg:-mt-3 lg:mb-3' : 'border-[#ECE9F6] hover:shadow-card'}`}
              >
                {p.popular && (
                  <span className="absolute -top-3 left-6 rounded-full bg-brand px-2.5 py-1 text-[10.5px] font-bold text-white">Most popular</span>
                )}
                <h3 className="text-[15px] font-bold text-ink">{p.name}</h3>
                <p className="mt-1 text-[12.5px] text-ink-muted">{p.blurb}</p>
                <div className="mt-5 flex items-end gap-1.5">
                  {p.price ? (
                    <>
                      <span className="text-[13px] font-semibold text-ink-muted">KES</span>
                      <span className="text-[32px] font-extrabold leading-none text-ink">{p.price}</span>
                    </>
                  ) : (
                    <span className="text-[26px] font-extrabold leading-none text-ink">Let’s talk</span>
                  )}
                </div>
                <p className="mt-1 text-[11.5px] text-ink-muted">{p.unit}</p>
                <Button
                  className="mt-5"
                  fullWidth
                  variant={p.popular ? 'primary' : 'outline'}
                  as={Link}
                  to="/register"
                >
                  {p.price ? 'Start free trial' : 'Contact sales'}
                </Button>
                <ul className="mt-5 space-y-2.5">
                  {p.features.map((f) => (
                    <li key={f} className="flex items-start gap-2 text-[12.5px] text-ink">
                      <CheckCircle2 size={14} className="mt-0.5 shrink-0 text-success" /> {f}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* TESTIMONIALS */}
      <section id="testimonials" className="scroll-mt-24 bg-white border-t border-[#ECE9F6]">
        <div className="mx-auto max-w-7xl px-5 sm:px-8 py-20">
          <div className="mx-auto max-w-2xl text-center">
            <p className="text-[11.5px] font-bold uppercase tracking-[0.16em] text-brand">Testimonials</p>
            <h2 className="mt-3 text-[28px] sm:text-[34px] font-bold tracking-tight text-ink leading-tight">
              HR teams that stopped chasing spreadsheets
            </h2>
          </div>
          <div className="mt-10 grid gap-5 lg:grid-cols-3">
            {testimonials.map((t) => (
              <figure key={t.name} className="flex flex-col rounded-2xl border border-[#ECE9F6] bg-surface p-6">
                <Quote size={20} className="text-brand-light" />
                <blockquote className="mt-3 flex-1 text-[13.5px] leading-relaxed text-ink">“{t.quote}”</blockquote>
                <div className="mt-5 flex items-center gap-2.5 border-t border-[#ECE9F6] pt-4">
                  <span className="grid h-9 w-9 place-items-center rounded-full bg-brand-deep text-[11px] font-bold text-white">{t.initials}</span>
                  <figcaption>
                    <p className="text-[12.5px] font-semibold text-ink">{t.name}</p>
                    <p className="text-[11.5px] text-ink-muted">{t.role}</p>
                  </figcaption>
                </div>
                <div className="mt-3 flex gap-0.5" aria-label="5 out of 5">
                  {[0, 1, 2, 3, 4].map((i) => <Star key={i} size={12} className="fill-warning text-warning" />)}
                </div>
              </figure>
            ))}
          </div>
          <p className="mt-6 text-center text-[11px] text-ink-muted">
            Illustrative composite testimonials from the demo organisation. Replace with verified customer
            quotes before publishing.
          </p>
        </div>
      </section>

      {/* CTA */}
      <section className="bg-brand-deep border-t border-white/10">
        <div className="mx-auto max-w-7xl px-5 sm:px-8 py-16 text-center">
          <h2 className="text-[26px] sm:text-[32px] font-bold tracking-tight text-white leading-tight">
            Ready to give your HR team its afternoons back?
          </h2>
          <p className="mx-auto mt-3 max-w-xl text-[14px] text-white/60">
            Start a 14-day trial, or book 30 minutes with our team and we will map your current process
            to PeopleCore.
          </p>
          <div className="mt-7 flex flex-col justify-center gap-3 sm:flex-row">
            <Button size="lg" as={Link} to="/register" iconRight={ArrowRight}>Get Started</Button>
            <Button size="lg" variant="outline" as={Link} to="/register" className="!border-white/25 !bg-white/5 !text-white hover:!bg-white/10">Request a Demo</Button>
          </div>
          <p className="mt-5 inline-flex items-center gap-1.5 text-[11.5px] text-white/40">
            <Clock size={12} /> Average onboarding for a 100-person company: under a week
          </p>
        </div>
      </section>
    </div>
  );
}
