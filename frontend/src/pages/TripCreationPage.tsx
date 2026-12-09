import { useSearchParams } from 'react-router-dom';
import { TripPlannerForm } from '../components/TripPlannerForm';

export function TripCreationPage() {
  const [searchParams] = useSearchParams();
  const initialDest = searchParams.get('destination') || 'Bali';

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-28 pb-20 space-y-10">
      <div className="max-w-2xl space-y-3">
        <div className="text-xs font-semibold uppercase tracking-[0.2em] text-[#84919C]">
          New Journey Brief
        </div>
        <h1 className="font-heading text-4xl sm:text-5xl font-bold text-[#101C2C]">
          Let&apos;s Design Your Next Journey.
        </h1>
        <p className="text-base text-[#84919C]">
          Our five specialized agents will collaborate in real time to craft a budget-verified
          itinerary around your brief.
        </p>
      </div>

      <TripPlannerForm initialDestination={initialDest} />
    </div>
  );
}
