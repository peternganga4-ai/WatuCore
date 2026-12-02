import HeroSection from './landing/HeroSection';
import FeaturesSection from './landing/FeaturesSection';
import ModulesSection from './landing/ModulesSection';
import BenefitsSection from './landing/BenefitsSection';
import SecuritySection from './landing/SecuritySection';
import PricingSection from './landing/PricingSection';
import ScenariosSection from './landing/ScenariosSection';
import CallToAction from './landing/CallToAction';

/** Public marketing page. Section order matches the in-page navigation anchors. */
export default function Landing() {
  return (
    <div>
      <HeroSection />
      <FeaturesSection />
      <ModulesSection />
      <BenefitsSection />
      <SecuritySection />
      <PricingSection />
      <ScenariosSection />
      <CallToAction />
    </div>
  );
}
