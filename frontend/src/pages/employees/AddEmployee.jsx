import { Link } from 'react-router-dom';
import { FormProvider } from 'react-hook-form';
import { ArrowLeft, ArrowRight, CheckCircle2 } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import { useUI } from '../../context/UIContext';
import { useAddEmployee } from './add/useAddEmployee';
import { steps } from './add/steps';
import StepNav from './add/StepNav';
import PersonalStep from './add/PersonalStep';
import EmploymentStep from './add/EmploymentStep';
import SalaryStep from './add/SalaryStep';
import EmergencyStep from './add/EmergencyStep';

/** Four-step onboarding wizard. Nothing is saved until the final step is submitted. */
export default function AddEmployee() {
  const { toast } = useUI();
  const wizard = useAddEmployee(toast);
  const { methods, values, step } = wizard;
  // Read errors here, in the component that owns useForm, so error changes re-render the steps.
  const errors = methods.formState.errors;
  const fieldProps = { register: methods.register, errors, values };

  return (
    <div>
      <PageHeader
        title="Add employee"
        description={'Create a complete employee record in four short steps. '
          + 'Nothing is saved until you confirm the summary.'}
        actions={(
          <Button variant="outline" icon={ArrowLeft} as={Link} to="/app/employees">Back to directory</Button>
        )}
      />

      <div className="grid gap-5 lg:grid-cols-[260px_1fr]">
        <StepNav step={step} setStep={wizard.setStep} />

        <FormProvider {...methods}>
          <form onSubmit={methods.handleSubmit(wizard.onSubmit)} noValidate>
            <Card>
              {step === 0 && <PersonalStep {...fieldProps} />}
              {step === 1 && (
                <EmploymentStep {...fieldProps} departments={wizard.departments}
                  departmentsError={wizard.departmentsError} />
              )}
              {step === 2 && <SalaryStep {...fieldProps} />}
              {step === 3 && <EmergencyStep {...fieldProps} />}
            </Card>

            <div className="mt-4 flex flex-col-reverse gap-2 sm:flex-row sm:items-center sm:justify-between">
              <Button type="button" variant="ghost" onClick={wizard.back} disabled={step === 0}
                icon={ArrowLeft}>
                Back
              </Button>
              <div className="flex flex-col-reverse gap-2 sm:flex-row">
                <Button type="button" variant="outline" as={Link} to="/app/employees">Cancel</Button>
                {step < steps.length - 1 ? (
                  <Button type="button" onClick={wizard.next} iconRight={ArrowRight}>Continue</Button>
                ) : (
                  <Button type="submit" icon={CheckCircle2} loading={wizard.submitting}>
                    Create employee
                  </Button>
                )}
              </div>
            </div>
          </form>
        </FormProvider>
      </div>
    </div>
  );
}
