import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Download,
  Sliders,
  Sun,
  MapPin,
  Building2,
  Wallet,
  CalendarDays,
  Clock,
  Utensils,
  CheckCircle2,
  AlertTriangle,
  ExternalLink,
  Loader2,
  Train,
  ShieldAlert,
} from 'lucide-react';
import { getTripPlan } from '../services/api';
import { downloadTravelPlanPdf } from '../services/pdfExport';
import { formatCurrency } from '../utils/formatCurrency';
import { DestinationMap } from '../components/DestinationMap';
import { GlassPanel } from '../components/GlassPanel';
import type { FinalTravelPlan } from '../types/travel';

export function TravelResultsPage() {
  const { tripId } = useParams<{ tripId: string }>();
  const [plan, setPlan] = useState<FinalTravelPlan | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [activeDay, setActiveDay] = useState(1);

  useEffect(() => {
    if (!tripId) return;
    setLoading(true);
    getTripPlan(tripId)
      .then((data) => {
        if (data.status !== 'completed') {
          setError('Your travel plan is still being prepared by the agent team.');
        } else {
          setPlan(data);
        }
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [tripId]);

  if (loading) {
    return (
      <div className="min-h-[65vh] flex items-center justify-center">
        <Loader2 className="w-7 h-7 animate-spin text-[#42D6C3]" />
      </div>
    );
  }

  if (error || !plan) {
    return (
      <div className="max-w-xl mx-auto px-4 pt-32 pb-20 text-center space-y-5">
        <AlertTriangle className="w-9 h-9 text-[#101C2C] mx-auto" />
        <p className="text-[#101C2C] font-medium">{error || 'Plan not found'}</p>
        <div className="flex justify-center gap-3">
          {tripId && (
            <Link
              to={`/agents/${tripId}`}
              className="px-5 py-2.5 rounded-[14px] bg-[#101C2C] text-white text-sm font-semibold"
            >
              View Agent Activity
            </Link>
          )}
          <Link
            to="/plan"
            className="px-5 py-2.5 rounded-[14px] border border-[#101C2C]/15 text-sm font-semibold text-[#101C2C]"
          >
            New Trip
          </Link>
        </div>
      </div>
    );
  }

  const cur = plan.request.currency || 'INR';
  const b = plan.budget_plan;
  const adv = plan.destination_plan.india_advisories;
  const tr = plan.destination_plan.transport_summary;

  const budgetItems = [
    { label: 'Intercity Transportation', value: b.transportation_budget },
    { label: 'Accommodation', value: b.accommodation_budget },
    { label: 'Food & Regional Dining', value: b.food_budget },
    { label: 'Local Travel', value: b.local_transport_budget },
    { label: 'Tourist Entry Tickets', value: b.entry_tickets_budget ?? b.activity_budget * 0.55 },
    { label: 'Adventure & Activities', value: b.adventure_budget ?? b.activity_budget * 0.45 },
    { label: 'Shopping & Crafts', value: b.shopping_budget ?? 0 },
    { label: 'Emergency Reserve (10%)', value: b.emergency_reserve },
  ];

  const currentDay =
    plan.itinerary_plan.days.find((d) => d.day_number === activeDay) ||
    plan.itinerary_plan.days[0];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-28 pb-20 space-y-12">
      {/* Editorial Header Banner */}
      <motion.div
        initial={{ opacity: 0, y: 18 }}
        animate={{ opacity: 1, y: 0 }}
        className="rounded-[24px] bg-[#101C2C] text-white p-7 sm:p-11 shadow-[0_24px_60px_rgba(16,28,44,0.20)]"
      >
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-8">
          <div className="space-y-4 max-w-3xl">
            <div className="text-xs font-semibold uppercase tracking-[0.2em] text-[#42D6C3]">
              Coordinator-Verified Itinerary · {plan.revision_count} Revision(s)
              {adv?.is_india_trip ? ` · ${adv.timezone}` : ''}
            </div>
            <h1 className="font-heading text-3xl sm:text-5xl font-bold leading-tight">
              {plan.destination_plan.destination_name}
              {adv?.state ? `, ${adv.state}` : plan.destination_plan.country ? `, ${plan.destination_plan.country}` : ''}
            </h1>
            <p className="text-white/80 text-sm sm:text-base leading-relaxed">
              {plan.coordinator_summary}
            </p>
            <div className="flex flex-wrap gap-5 text-xs text-white/75 pt-1">
              <span className="flex items-center gap-1.5">
                <MapPin className="w-4 h-4 text-[#42D6C3]" /> From {plan.request.starting_location}
              </span>
              <span className="flex items-center gap-1.5">
                <CalendarDays className="w-4 h-4 text-[#42D6C3]" /> {plan.request.departure_date} →{' '}
                {plan.request.return_date}
              </span>
              <span className="flex items-center gap-1.5">
                <Sun className="w-4 h-4 text-[#42D6C3]" /> {plan.destination_plan.weather.summary}
              </span>
            </div>
          </div>

          <div className="flex flex-wrap gap-3 shrink-0">
            <Link
              to={`/manage/${plan.trip_id}`}
              className="inline-flex items-center gap-2 px-5 py-3 rounded-[14px] glass-dark text-white text-sm font-semibold hover:border-[#42D6C3]/60 transition-colors"
            >
              <Sliders className="w-4 h-4 text-[#42D6C3]" /> Customize Trip
            </Link>
            <button
              onClick={() => downloadTravelPlanPdf(plan)}
              className="inline-flex items-center gap-2 px-5 py-3 rounded-[14px] bg-[#42D6C3] text-[#101C2C] text-sm font-heading font-bold hover:shadow-[0_0_24px_rgba(66,214,195,0.4)] transition-all cursor-pointer"
            >
              <Download className="w-4 h-4" /> Download PDF
            </button>
          </div>
        </div>
      </motion.div>

      {/* Transportation & India Advisories Row */}
      {(tr || adv?.is_india_trip) && (
        <div className="grid lg:grid-cols-2 gap-6">
          {tr && (
            <div className="rounded-[22px] bg-white border border-[#101C2C]/10 p-6 sm:p-7 shadow-sm space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="font-heading text-lg font-bold text-[#101C2C] flex items-center gap-2">
                  <Train className="w-5 h-5 text-[#42D6C3]" />
                  Intercity Transportation Intelligence
                </h2>
                <span className="px-2.5 py-1 rounded-[10px] bg-[#101C2C] text-[#42D6C3] text-[11px] font-semibold uppercase">
                  {tr.transport_type}
                </span>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                <div className="p-3 rounded-[12px] bg-[#F5F7F6]">
                  <div className="text-[#84919C]">Route</div>
                  <div className="font-semibold text-[#101C2C] mt-0.5 truncate">
                    {tr.starting_point} → {tr.destination}
                  </div>
                </div>
                <div className="p-3 rounded-[12px] bg-[#F5F7F6]">
                  <div className="text-[#84919C]">Est. Distance</div>
                  <div className="font-semibold text-[#101C2C] mt-0.5">
                    {tr.estimated_distance_km ? `${tr.estimated_distance_km} km` : 'Route-based'}
                  </div>
                </div>
                <div className="p-3 rounded-[12px] bg-[#F5F7F6]">
                  <div className="text-[#84919C]">Est. Duration</div>
                  <div className="font-semibold text-[#101C2C] mt-0.5">
                    {tr.estimated_duration_hours ? `${tr.estimated_duration_hours} hrs` : 'Varies'}
                  </div>
                </div>
                <div className="p-3 rounded-[12px] bg-[#101C2C] text-white">
                  <div className="text-[#84919C]">Est. Round-Trip</div>
                  <div className="font-heading font-bold text-[#42D6C3] mt-0.5">
                    {formatCurrency(tr.estimated_cost, cur)}
                  </div>
                </div>
              </div>

              <div className="flex flex-wrap items-center justify-between gap-3 text-xs text-[#84919C]">
                <span className="max-w-md">{tr.notes}</span>
                {tr.provider_link && (
                  <a
                    href={tr.provider_link}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 font-semibold text-[#101C2C] hover:text-[#42D6C3]"
                  >
                    Official Provider Portal <ExternalLink className="w-3.5 h-3.5" />
                  </a>
                )}
              </div>
            </div>
          )}

          {adv?.is_india_trip && (
            <div className="rounded-[22px] bg-white border border-[#101C2C]/10 p-6 sm:p-7 shadow-sm space-y-4">
              <h2 className="font-heading text-lg font-bold text-[#101C2C] flex items-center gap-2">
                <ShieldAlert className="w-5 h-5 text-[#42D6C3]" />
                Regional &amp; Permit Advisories
              </h2>
              <div className="grid sm:grid-cols-2 gap-3 text-xs">
                <div className="p-3 rounded-[12px] bg-[#F5F7F6]">
                  <div className="text-[#84919C]">Regional Language</div>
                  <div className="font-semibold text-[#101C2C] mt-0.5">{adv.regional_language}</div>
                </div>
                <div className="p-3 rounded-[12px] bg-[#F5F7F6]">
                  <div className="text-[#84919C]">Signature Cuisine</div>
                  <div className="font-semibold text-[#101C2C] mt-0.5 truncate">
                    {adv.regional_cuisine}
                  </div>
                </div>
              </div>
              {adv.permit_advisory && (
                <div className="p-3.5 rounded-[12px] bg-[#101C2C] text-white text-xs">
                  <span className="font-semibold text-[#42D6C3]">Permit Required: </span>
                  {adv.permit_advisory}
                </div>
              )}
              {adv.monsoon_advisory && (
                <p className="text-xs text-[#84919C]">
                  <strong className="text-[#101C2C]">Weather &amp; Road Advisory:</strong>{' '}
                  {adv.monsoon_advisory}
                </p>
              )}
              {adv.cultural_notes && (
                <p className="text-xs text-[#84919C]">
                  <strong className="text-[#101C2C]">Cultural Etiquette:</strong> {adv.cultural_notes}
                </p>
              )}
            </div>
          )}
        </div>
      )}

      {/* Budget & Weather Row */}
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 rounded-[22px] bg-white border border-[#101C2C]/10 p-6 sm:p-8 shadow-sm space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="font-heading text-xl font-bold text-[#101C2C] flex items-center gap-2.5">
              <Wallet className="w-5 h-5 text-[#42D6C3]" />
              Budget Optimization ({b.budget_category || 'standard'} tier)
            </h2>
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-[10px] text-xs font-semibold bg-[#101C2C] text-[#42D6C3]">
              <CheckCircle2 className="w-3.5 h-3.5" />
              {b.is_within_budget ? 'Within Budget' : 'Over Target Budget'}
            </span>
          </div>

          <div className="grid sm:grid-cols-4 gap-4">
            <div className="p-4 rounded-[16px] bg-[#F5F7F6] border border-[#101C2C]/10">
              <div className="text-xs text-[#84919C]">Group Budget</div>
              <div className="font-heading text-xl font-bold text-[#101C2C] mt-1">
                {formatCurrency(b.total_budget, cur)}
              </div>
            </div>
            <div className="p-4 rounded-[16px] bg-[#F5F7F6] border border-[#101C2C]/10">
              <div className="text-xs text-[#84919C]">Estimated Total</div>
              <div className="font-heading text-xl font-bold text-[#101C2C] mt-1">
                {formatCurrency(b.total_estimated_cost, cur)}
              </div>
            </div>
            <div className="p-4 rounded-[16px] bg-[#F5F7F6] border border-[#101C2C]/10">
              <div className="text-xs text-[#84919C]">Per Person / Day</div>
              <div className="font-heading text-sm font-bold text-[#101C2C] mt-1.5">
                {formatCurrency(b.per_person_budget || b.total_estimated_cost, cur)} ·{' '}
                {formatCurrency(b.budget_per_day || 0, cur)}/d
              </div>
            </div>
            <div className="p-4 rounded-[16px] bg-[#101C2C] text-white">
              <div className="text-xs text-[#84919C]">Remaining Buffer</div>
              <div className="font-heading text-xl font-bold text-[#42D6C3] mt-1">
                {formatCurrency(b.remaining_budget, cur)}
              </div>
            </div>
          </div>

          <div className="space-y-3">
            {budgetItems.map((item) => {
              const pct = Math.min(
                100,
                Math.round((item.value / Math.max(1, b.total_estimated_cost)) * 100)
              );
              return (
                <div key={item.label} className="space-y-1.5">
                  <div className="flex justify-between text-xs">
                    <span className="font-medium text-[#101C2C]/80">{item.label}</span>
                    <span className="font-semibold text-[#101C2C]">
                      {formatCurrency(item.value, cur)} ({pct}%)
                    </span>
                  </div>
                  <div className="w-full h-1.5 rounded-full bg-[#101C2C]/10 overflow-hidden">
                    <div
                      className="h-full rounded-full bg-[#42D6C3]"
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>

          {b.cost_saving_alternatives.length > 0 && (
            <div className="p-4 rounded-[16px] bg-[#F5F7F6] border border-[#101C2C]/10 text-xs space-y-1.5">
              <div className="font-semibold text-[#101C2C]">Budget Agent Notes</div>
              <ul className="list-disc list-inside text-[#84919C] space-y-1">
                {b.cost_saving_alternatives.map((tip, i) => (
                  <li key={i}>{tip}</li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {/* Weather & Coordinator Notes */}
        <div className="rounded-[22px] bg-white border border-[#101C2C]/10 p-6 sm:p-8 shadow-sm space-y-6">
          <h2 className="font-heading text-xl font-bold text-[#101C2C] flex items-center gap-2.5">
            <Sun className="w-5 h-5 text-[#42D6C3]" />
            Weather &amp; Advisory
          </h2>

          <div className="p-4 rounded-[16px] bg-[#101C2C] text-white space-y-1.5 text-xs">
            <div className="font-semibold text-[#42D6C3]">
              Seasonal Suitability: {plan.destination_plan.weather.seasonal_suitability}
            </div>
            <p className="text-white/80">{plan.destination_plan.weather.summary}</p>
            <div className="text-[11px] text-[#84919C]">
              Source: {plan.destination_plan.weather.source_label}
            </div>
          </div>

          <div className="space-y-2.5">
            <div className="text-[11px] font-semibold uppercase tracking-[0.16em] text-[#84919C]">
              Coordinator Recommendations
            </div>
            <ul className="space-y-2.5">
              {plan.travel_recommendations.map((rec, i) => (
                <li key={i} className="text-xs text-[#101C2C]/85 flex items-start gap-2 leading-relaxed">
                  <CheckCircle2 className="w-4 h-4 text-[#42D6C3] shrink-0 mt-0.5" />
                  <span>{rec}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      {/* Accommodations */}
      <section className="space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="font-heading text-2xl sm:text-3xl font-bold text-[#101C2C] dark:text-white flex items-center gap-2.5">
            <Building2 className="w-6 h-6 text-[#42D6C3]" />
            Recommended Accommodations
          </h2>
          <span className="text-xs text-[#84919C]">Source: {plan.hotel_plan.data_source}</span>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {plan.hotel_plan.recommended_hotels.map((hotel) => {
            const isSelected = plan.hotel_plan.selected_hotel?.name === hotel.name;
            return (
              <GlassPanel
                key={hotel.name}
                variant={isSelected ? 'dark' : 'light'}
                className={`p-6 flex flex-col justify-between space-y-4 ${
                  isSelected ? 'border-[#42D6C3]/60' : ''
                }`}
              >
                <div className="space-y-3">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h3 className="font-heading font-bold text-lg">{hotel.name}</h3>
                      <p className="text-xs text-[#84919C]">
                        {hotel.location} · {hotel.accommodation_type}
                      </p>
                    </div>
                    {isSelected && (
                      <span className="px-2.5 py-1 rounded-[10px] text-[11px] font-semibold bg-[#42D6C3] text-[#101C2C]">
                        Selected
                      </span>
                    )}
                  </div>

                  <div className="flex items-baseline gap-2">
                    <span className="font-heading text-2xl font-bold">
                      {formatCurrency(hotel.price_per_night, cur)}
                    </span>
                    <span className="text-xs text-[#84919C]">/ night (est.)</span>
                  </div>

                  <div className="text-xs text-[#84919C] space-y-1">
                    <div>
                      Rating:{' '}
                      {hotel.rating_verified && hotel.rating
                        ? `${hotel.rating} / 5 (Verified)`
                        : 'Unverified / Not available'}
                    </div>
                    {hotel.distance_from_attractions_km != null && (
                      <div>Distance to center: {hotel.distance_from_attractions_km} km</div>
                    )}
                  </div>
                </div>

                {hotel.booking_link && (
                  <a
                    href={hotel.booking_link}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#42D6C3] hover:underline"
                  >
                    Visit property website <ExternalLink className="w-3.5 h-3.5" />
                  </a>
                )}
              </GlassPanel>
            );
          })}
        </div>
      </section>

      {/* Day-Wise Itinerary & Interactive Map */}
      <div className="grid lg:grid-cols-5 gap-8">
        <div className="lg:col-span-3 space-y-5">
          <h2 className="font-heading text-2xl sm:text-3xl font-bold text-[#101C2C] dark:text-white flex items-center gap-2.5">
            <CalendarDays className="w-6 h-6 text-[#42D6C3]" />
            Day-Wise Itinerary
          </h2>

          <div className="flex flex-wrap gap-2">
            {plan.itinerary_plan.days.map((day) => (
              <button
                key={day.day_number}
                onClick={() => setActiveDay(day.day_number)}
                className={`px-4 py-2 rounded-[12px] text-xs font-semibold transition-all cursor-pointer ${
                  currentDay?.day_number === day.day_number
                    ? 'bg-[#101C2C] text-[#42D6C3]'
                    : 'bg-white border border-[#101C2C]/10 text-[#101C2C] hover:border-[#42D6C3]'
                }`}
              >
                Day {day.day_number}
              </button>
            ))}
          </div>

          {currentDay && (
            <div className="rounded-[22px] bg-white border border-[#101C2C]/10 p-6 sm:p-7 shadow-sm space-y-6">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#101C2C]/10 pb-4">
                <div>
                  <h3 className="font-heading font-bold text-lg text-[#101C2C]">
                    Day {currentDay.day_number}: {currentDay.theme}
                  </h3>
                  <p className="text-xs text-[#84919C]">{currentDay.date}</p>
                </div>
                <div className="flex items-center gap-4 text-xs text-[#84919C]">
                  <span className="flex items-center gap-1">
                    <Clock className="w-4 h-4 text-[#42D6C3]" /> ~{currentDay.travel_duration_minutes}{' '}
                    min transit
                  </span>
                  <span className="font-semibold text-[#101C2C]">
                    Est. {formatCurrency(currentDay.estimated_daily_expenses, cur)}
                  </span>
                </div>
              </div>

              {[
                { label: 'Morning', items: currentDay.morning_activities },
                { label: 'Afternoon', items: currentDay.afternoon_activities },
                { label: 'Evening', items: currentDay.evening_activities },
              ].map((block) => (
                <div key={block.label} className="space-y-2.5">
                  <div className="text-[11px] font-semibold uppercase tracking-[0.16em] text-[#84919C]">
                    {block.label}
                  </div>
                  {block.items.length === 0 ? (
                    <p className="text-xs text-[#84919C]">Leisure &amp; rest</p>
                  ) : (
                    block.items.map((slot, idx) => (
                      <div
                        key={idx}
                        className="p-4 rounded-[14px] bg-[#F5F7F6] border border-[#101C2C]/10 space-y-1"
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-heading font-semibold text-sm text-[#101C2C]">
                            {slot.title}
                          </span>
                          <span className="text-xs text-[#84919C]">
                            {slot.duration_hours}h ·{' '}
                            {slot.estimated_cost > 0
                              ? formatCurrency(slot.estimated_cost, cur)
                              : 'Included'}
                          </span>
                        </div>
                        <p className="text-xs text-[#84919C] leading-relaxed">{slot.description}</p>
                      </div>
                    ))
                  )}
                </div>
              ))}

              <div className="pt-3 border-t border-[#101C2C]/10 space-y-2">
                <div className="text-xs font-semibold text-[#101C2C] flex items-center gap-1.5">
                  <Utensils className="w-4 h-4 text-[#42D6C3]" /> Regional Dining &amp; Local Experiences
                </div>
                <p className="text-xs text-[#84919C]">
                  {currentDay.food_recommendations.join(' · ')}
                </p>
              </div>
            </div>
          )}
        </div>

        <div className="lg:col-span-2 space-y-4">
          <h2 className="font-heading text-2xl sm:text-3xl font-bold text-[#101C2C] dark:text-white flex items-center gap-2.5">
            <MapPin className="w-6 h-6 text-[#42D6C3]" />
            Destination Map
          </h2>
          <DestinationMap
            destinationName={plan.destination_plan.destination_name}
            centerLat={plan.destination_plan.latitude}
            centerLon={plan.destination_plan.longitude}
            attractions={plan.destination_plan.attractions}
            hotels={plan.hotel_plan.recommended_hotels}
            selectedHotelName={plan.hotel_plan.selected_hotel?.name}
          />
        </div>
      </div>
    </div>
  );
}
