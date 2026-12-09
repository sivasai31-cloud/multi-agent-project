import { useState, useEffect, FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  MapPin,
  Calendar,
  Users,
  Wallet,
  Building2,
  Compass,
  ArrowRight,
  Loader2,
  AlertCircle,
  Check,
  Train,
} from 'lucide-react';
import {
  startTripPlan,
  fetchIndiaStatesAndCategories,
  fetchIndiaDestinations,
} from '../services/api';
import { formatCurrency } from '../utils/formatCurrency';

const ACTIVITY_OPTIONS = [
  'Cultural & Heritage',
  'Spiritual & Temples',
  'Hill Stations & Views',
  'Adventure & Trekking',
  'Wildlife & Safaris',
  'Beaches & Coastal',
  'Local Food & Bazaars',
  'Waterfalls & Nature',
];

const TRAVEL_STYLES = [
  { value: 'balanced', label: 'Balanced Editorial' },
  { value: 'cultural', label: 'Cultural Immersion' },
  { value: 'adventure', label: 'Active & Adventure' },
  { value: 'relaxed', label: 'Slow & Relaxed' },
  { value: 'luxury', label: 'Refined Luxury' },
  { value: 'budget', label: 'Smart Budget' },
];

const BUDGET_CATEGORIES = [
  { value: 'backpacker', label: 'Backpacker' },
  { value: 'budget', label: 'Budget' },
  { value: 'standard', label: 'Standard' },
  { value: 'premium', label: 'Premium' },
  { value: 'luxury', label: 'Luxury' },
];

const TRANSPORT_MODES = [
  { value: 'train', label: 'Train (Indian Railways)' },
  { value: 'flight', label: 'Flight' },
  { value: 'bus', label: 'Bus' },
  { value: 'car', label: 'Car / Cab' },
  { value: 'bike', label: 'Bike / Motorcycle' },
  { value: 'self-drive', label: 'Self-Drive' },
];

const ACCOMMODATION_TYPES = [
  { value: 'hotel', label: 'Hotel' },
  { value: 'homestay', label: 'Homestay' },
  { value: 'resort', label: 'Resort' },
  { value: 'boutique', label: 'Boutique Stay' },
  { value: 'hostel', label: 'Hostel' },
];

const DIETARY_OPTIONS = [
  { value: 'no_restriction', label: 'No Restriction' },
  { value: 'vegetarian', label: 'Vegetarian' },
  { value: 'jain', label: 'Jain (Pure Veg, No Onion/Garlic)' },
  { value: 'vegan', label: 'Vegan' },
];

function defaultDate(offsetDays: number): string {
  const d = new Date();
  d.setDate(d.getDate() + offsetDays);
  return d.toISOString().split('T')[0];
}

interface TripPlannerFormProps {
  initialDestination?: string;
  initialState?: string;
}

export function TripPlannerForm({
  initialDestination = 'Munnar',
  initialState = 'Kerala',
}: TripPlannerFormProps) {
  const navigate = useNavigate();

  const [step, setStep] = useState<1 | 2>(1);
  const [indiaStates, setIndiaStates] = useState<string[]>([]);
  const [stateDestinations, setStateDestinations] = useState<string[]>([]);

  const [startingLocation, setStartingLocation] = useState('Bengaluru');
  const [destinationState, setDestinationState] = useState(initialState);
  const [destination, setDestination] = useState(initialDestination);
  const [multiCityStops, setMultiCityStops] = useState('');
  const [departureDate, setDepartureDate] = useState(defaultDate(14));
  const [returnDate, setReturnDate] = useState(defaultDate(18));
  const [adults, setAdults] = useState(2);
  const [children, setChildren] = useState(0);
  const [totalBudget, setTotalBudget] = useState(45000);
  const [currency, setCurrency] = useState('INR');
  const [budgetCategory, setBudgetCategory] = useState('standard');
  const [preferredTransport, setPreferredTransport] = useState('train');
  const [travelStyle, setTravelStyle] = useState('balanced');
  const [accommodationPref, setAccommodationPref] = useState('hotel');
  const [dietaryPref, setDietaryPref] = useState('no_restriction');
  const [selectedActivities, setSelectedActivities] = useState<string[]>([
    'Cultural & Heritage',
    'Local Food & Bazaars',
    'Hill Stations & Views',
  ]);
  const [customActivity, setCustomActivity] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchIndiaStatesAndCategories()
      .then((res) => setIndiaStates(res.states))
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (!destinationState || destinationState === 'Other') {
      setStateDestinations([]);
      return;
    }
    fetchIndiaDestinations({ state: destinationState })
      .then((items) => setStateDestinations(items.map((i) => i.name)))
      .catch(() => {});
  }, [destinationState]);

  useEffect(() => {
    if (initialDestination) setDestination(initialDestination);
    if (initialState !== undefined) setDestinationState(initialState);
  }, [initialDestination, initialState]);

  const toggleActivity = (act: string) => {
    setSelectedActivities((prev) =>
      prev.includes(act) ? prev.filter((a) => a !== act) : [...prev, act]
    );
  };

  const numTravelers = Math.max(1, Number(adults) + Number(children));
  const nights = Math.max(
    1,
    Math.round(
      (new Date(returnDate).getTime() - new Date(departureDate).getTime()) / (1000 * 60 * 60 * 24)
    ) || 1
  );

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError('');

    if (new Date(returnDate) <= new Date(departureDate)) {
      setError('Return date must be after departure date.');
      return;
    }

    const activities = [...selectedActivities];
    if (customActivity.trim()) activities.push(customActivity.trim());
    const stops = multiCityStops
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);

    setSubmitting(true);
    try {
      const res = await startTripPlan({
        starting_location: startingLocation.trim(),
        destination: destination.trim(),
        destination_state: destinationState && destinationState !== 'Other' ? destinationState : null,
        additional_stops: stops,
        departure_date: departureDate,
        return_date: returnDate,
        num_travelers: numTravelers,
        adults: Number(adults),
        children: Number(children),
        total_budget: Number(totalBudget),
        currency,
        travel_style: travelStyle,
        budget_category: budgetCategory,
        preferred_transport: preferredTransport,
        accommodation_preference: accommodationPref,
        dietary_preference: dietaryPref,
        preferred_activities: activities,
      });
      localStorage.setItem('voyageai-last-trip', res.trip_id);
      navigate(`/agents/${res.trip_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to start planning');
      setSubmitting(false);
    }
  };

  const inputClass =
    'w-full px-4 py-3 rounded-[14px] border border-[#101C2C]/15 dark:border-white/15 bg-[#F5F7F6] dark:bg-[#0B1420] text-sm text-[#101C2C] dark:text-white focus:border-[#42D6C3] focus:bg-white dark:focus:bg-[#101C2C] outline-none transition-all';

  return (
    <div className="grid lg:grid-cols-12 gap-8 items-start">
      <form
        onSubmit={handleSubmit}
        className="lg:col-span-8 bg-white dark:bg-[#101C2C] rounded-[24px] border border-[#101C2C]/10 dark:border-white/10 p-6 sm:p-9 shadow-[0_20px_50px_rgba(16,28,44,0.06)] space-y-8"
      >
        {/* Step Indicator */}
        <div className="flex items-center justify-between border-b border-[#101C2C]/10 pb-5">
          <div className="flex items-center gap-6">
            <button
              type="button"
              onClick={() => setStep(1)}
              className={`flex items-center gap-2.5 text-sm font-heading font-semibold cursor-pointer ${
                step === 1 ? 'text-[#101C2C]' : 'text-[#84919C]'
              }`}
            >
              <span
                className={`w-7 h-7 rounded-[10px] flex items-center justify-center text-xs font-bold ${
                  step === 1
                    ? 'bg-[#101C2C] text-[#42D6C3]'
                    : 'bg-[#42D6C3]/20 text-[#101C2C]'
                }`}
              >
                01
              </span>
              Route, Dates &amp; Budget
            </button>
            <div className="w-8 h-px bg-[#101C2C]/15" />
            <button
              type="button"
              onClick={() => setStep(2)}
              className={`flex items-center gap-2.5 text-sm font-heading font-semibold cursor-pointer ${
                step === 2 ? 'text-[#101C2C]' : 'text-[#84919C]'
              }`}
            >
              <span
                className={`w-7 h-7 rounded-[10px] flex items-center justify-center text-xs font-bold ${
                  step === 2
                    ? 'bg-[#101C2C] text-[#42D6C3]'
                    : 'bg-[#101C2C]/10 text-[#84919C]'
                }`}
              >
                02
              </span>
              Transport, Stay &amp; Cuisine
            </button>
          </div>
          <span className="text-xs text-[#84919C] hidden sm:inline">Step {step} of 2</span>
        </div>

        {error && (
          <div className="flex items-center gap-2.5 p-4 rounded-[14px] bg-[#101C2C] text-white text-sm">
            <AlertCircle className="w-4 h-4 text-[#42D6C3] shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {step === 1 ? (
          <motion.div
            key="step1"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-6"
          >
            <div className="grid sm:grid-cols-3 gap-5">
              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C] flex items-center gap-1.5">
                  <MapPin className="w-3.5 h-3.5 text-[#42D6C3]" /> Starting City
                </label>
                <input
                  type="text"
                  required
                  value={startingLocation}
                  onChange={(e) => setStartingLocation(e.target.value)}
                  placeholder="e.g. Bengaluru, Mumbai, Delhi"
                  className={inputClass}
                />
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C]">
                  Destination State
                </label>
                <select
                  value={destinationState}
                  onChange={(e) => setDestinationState(e.target.value)}
                  className={inputClass}
                >
                  <option value="">Any / Auto-detect</option>
                  {indiaStates.map((st) => (
                    <option key={st} value={st}>
                      {st}
                    </option>
                  ))}
                  <option value="Other">Other State / International</option>
                </select>
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C] flex items-center gap-1.5">
                  <Compass className="w-3.5 h-3.5 text-[#42D6C3]" /> Destination City / Place
                </label>
                <input
                  type="text"
                  required
                  list="india-dest-suggestions"
                  value={destination}
                  onChange={(e) => setDestination(e.target.value)}
                  placeholder="e.g. Munnar, Jaipur, Hampi"
                  className={inputClass}
                />
                <datalist id="india-dest-suggestions">
                  {stateDestinations.map((d) => (
                    <option key={d} value={d} />
                  ))}
                </datalist>
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C]">
                Multi-City Stops (Optional, comma-separated)
              </label>
              <input
                type="text"
                value={multiCityStops}
                onChange={(e) => setMultiCityStops(e.target.value)}
                placeholder="e.g. Kochi, Alleppey (for multi-city journeys)"
                className={inputClass}
              />
            </div>

            <div className="grid sm:grid-cols-4 gap-5">
              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C] flex items-center gap-1.5">
                  <Calendar className="w-3.5 h-3.5 text-[#42D6C3]" /> Departure
                </label>
                <input
                  type="date"
                  required
                  value={departureDate}
                  onChange={(e) => setDepartureDate(e.target.value)}
                  className={inputClass}
                />
              </div>
              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C] flex items-center gap-1.5">
                  <Calendar className="w-3.5 h-3.5 text-[#42D6C3]" /> Return
                </label>
                <input
                  type="date"
                  required
                  value={returnDate}
                  onChange={(e) => setReturnDate(e.target.value)}
                  className={inputClass}
                />
              </div>
              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C] flex items-center gap-1.5">
                  <Users className="w-3.5 h-3.5 text-[#42D6C3]" /> Adults
                </label>
                <input
                  type="number"
                  min={1}
                  max={20}
                  required
                  value={adults}
                  onChange={(e) => setAdults(Number(e.target.value))}
                  className={inputClass}
                />
              </div>
              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C]">
                  Children
                </label>
                <input
                  type="number"
                  min={0}
                  max={15}
                  value={children}
                  onChange={(e) => setChildren(Number(e.target.value))}
                  className={inputClass}
                />
              </div>
            </div>

            <div className="grid sm:grid-cols-2 gap-5">
              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C] flex items-center gap-1.5">
                  <Wallet className="w-3.5 h-3.5 text-[#42D6C3]" /> Total Group Budget
                </label>
                <div className="flex gap-2">
                  <select
                    value={currency}
                    onChange={(e) => setCurrency(e.target.value)}
                    className="px-3.5 py-3 rounded-[14px] border border-[#101C2C]/15 bg-[#F5F7F6] text-sm font-semibold text-[#101C2C] outline-none focus:border-[#42D6C3]"
                  >
                    <option value="INR">INR (₹)</option>
                    <option value="USD">USD ($)</option>
                    <option value="EUR">EUR (€)</option>
                    <option value="GBP">GBP (£)</option>
                  </select>
                  <input
                    type="number"
                    min={500}
                    step={500}
                    required
                    value={totalBudget}
                    onChange={(e) => setTotalBudget(Number(e.target.value))}
                    className={inputClass}
                  />
                </div>
              </div>

              <div className="flex items-end justify-end">
                <button
                  type="button"
                  onClick={() => setStep(2)}
                  className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-7 py-3.5 rounded-[14px] bg-[#101C2C] text-white text-sm font-heading font-semibold hover:shadow-[0_0_24px_rgba(66,214,195,0.2)] transition-all cursor-pointer"
                >
                  Continue to Preferences
                  <ArrowRight className="w-4 h-4 text-[#42D6C3]" />
                </button>
              </div>
            </div>
          </motion.div>
        ) : (
          <motion.div
            key="step2"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-6"
          >
            <div className="grid sm:grid-cols-2 gap-5">
              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C] flex items-center gap-1.5">
                  <Train className="w-3.5 h-3.5 text-[#42D6C3]" /> Preferred Transport
                </label>
                <select
                  value={preferredTransport}
                  onChange={(e) => setPreferredTransport(e.target.value)}
                  className={inputClass}
                >
                  {TRANSPORT_MODES.map((m) => (
                    <option key={m.value} value={m.value}>
                      {m.label}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C]">
                  Budget Category
                </label>
                <select
                  value={budgetCategory}
                  onChange={(e) => setBudgetCategory(e.target.value)}
                  className={inputClass}
                >
                  {BUDGET_CATEGORIES.map((c) => (
                    <option key={c.value} value={c.value}>
                      {c.label}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="grid sm:grid-cols-3 gap-5">
              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C]">
                  Travel Style
                </label>
                <select
                  value={travelStyle}
                  onChange={(e) => setTravelStyle(e.target.value)}
                  className={inputClass}
                >
                  {TRAVEL_STYLES.map((s) => (
                    <option key={s.value} value={s.value}>
                      {s.label}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C] flex items-center gap-1.5">
                  <Building2 className="w-3.5 h-3.5 text-[#42D6C3]" /> Stay Category
                </label>
                <select
                  value={accommodationPref}
                  onChange={(e) => setAccommodationPref(e.target.value)}
                  className={inputClass}
                >
                  {ACCOMMODATION_TYPES.map((a) => (
                    <option key={a.value} value={a.value}>
                      {a.label}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C]">
                  Dietary Preference
                </label>
                <select
                  value={dietaryPref}
                  onChange={(e) => setDietaryPref(e.target.value)}
                  className={inputClass}
                >
                  {DIETARY_OPTIONS.map((d) => (
                    <option key={d.value} value={d.value}>
                      {d.label}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="space-y-3">
              <label className="text-xs font-semibold uppercase tracking-wider text-[#84919C] block">
                Preferred Experiences
              </label>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
                {ACTIVITY_OPTIONS.map((act) => {
                  const active = selectedActivities.includes(act);
                  return (
                    <button
                      type="button"
                      key={act}
                      onClick={() => toggleActivity(act)}
                      className={`px-3 py-2.5 rounded-[14px] text-xs font-medium border text-left flex items-center justify-between gap-1.5 transition-all cursor-pointer ${
                        active
                          ? 'bg-[#101C2C] border-[#101C2C] text-white'
                          : 'bg-[#F5F7F6] border-[#101C2C]/10 text-[#101C2C]/80 hover:border-[#42D6C3]'
                      }`}
                    >
                      <span className="truncate">{act}</span>
                      {active && <Check className="w-3.5 h-3.5 text-[#42D6C3] shrink-0" />}
                    </button>
                  );
                })}
              </div>
              <input
                type="text"
                value={customActivity}
                onChange={(e) => setCustomActivity(e.target.value)}
                placeholder="Optional custom interest (e.g., Tea tasting, Toy train, Temple aarti)"
                className={inputClass}
              />
            </div>

            <div className="flex flex-wrap items-center justify-between gap-4 pt-2">
              <button
                type="button"
                onClick={() => setStep(1)}
                className="text-sm font-medium text-[#84919C] hover:text-[#101C2C] cursor-pointer"
              >
                ← Back to Route &amp; Dates
              </button>

              <button
                type="submit"
                disabled={submitting}
                className="group inline-flex items-center gap-2.5 px-7 py-4 rounded-[16px] bg-[#42D6C3] text-[#101C2C] font-heading font-bold text-sm sm:text-base hover:shadow-[0_0_28px_rgba(66,214,195,0.4)] disabled:opacity-60 transition-all cursor-pointer"
              >
                {submitting ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" /> Dispatching Agents...
                  </>
                ) : (
                  <>
                    Generate My Travel Plan
                    <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                  </>
                )}
              </button>
            </div>
          </motion.div>
        )}
      </form>

      {/* Live Trip Summary Panel */}
      <aside className="lg:col-span-4 rounded-[24px] bg-[#101C2C] text-white p-7 shadow-[0_24px_60px_rgba(16,28,44,0.18)] space-y-6">
        <div className="space-y-1">
          <div className="text-[11px] uppercase tracking-[0.2em] text-[#42D6C3] font-semibold">
            Live Trip Brief
          </div>
          <h3 className="font-heading text-2xl font-bold">
            {destination || 'Select Destination'}
            {destinationState && destinationState !== 'Other' ? `, ${destinationState}` : ''}
          </h3>
          <p className="text-xs text-[#84919C]">
            Departing from {startingLocation || '—'} via {preferredTransport}
          </p>
        </div>

        <div className="space-y-3.5 pt-2 border-t border-white/10 text-sm">
          <div className="flex justify-between">
            <span className="text-[#84919C]">Duration</span>
            <span className="font-semibold">
              {nights} Night{nights > 1 ? 's' : ''} / {nights + 1} Days
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-[#84919C]">Travelers</span>
            <span className="font-semibold">
              {adults} Adult{adults > 1 ? 's' : ''}
              {children > 0 ? `, ${children} Child${children > 1 ? 'ren' : ''}` : ''}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-[#84919C]">Total Budget</span>
            <span className="font-heading font-bold text-[#42D6C3]">
              {formatCurrency(totalBudget, currency)}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-[#84919C]">Per Person</span>
            <span className="font-medium text-white/90">
              {formatCurrency(totalBudget / numTravelers, currency)}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-[#84919C]">10% Emergency Reserve</span>
            <span className="font-medium text-white/80">
              {formatCurrency(totalBudget * 0.1, currency)}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-[#84919C]">Tier &amp; Stay</span>
            <span className="font-medium capitalize">
              {budgetCategory} · {accommodationPref}
            </span>
          </div>
        </div>

        <div className="pt-4 border-t border-white/10 space-y-2">
          <div className="text-[11px] uppercase tracking-[0.16em] text-[#84919C]">
            Dietary &amp; Focus
          </div>
          <p className="text-xs text-white/80 leading-relaxed">
            {dietaryPref.replace('_', ' ')} ·{' '}
            {selectedActivities.slice(0, 3).join(' · ') || 'General sightseeing'}
          </p>
        </div>
      </aside>
    </div>
  );
}
