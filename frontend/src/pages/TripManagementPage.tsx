import { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  Download,
  RefreshCw,
  Plus,
  Trash2,
  Building2,
  Calendar,
  Wallet,
  CheckCircle2,
  Loader2,
  FolderOpen,
} from 'lucide-react';
import { getTripPlan, listTrips, updateTripPlan } from '../services/api';
import { downloadTravelPlanPdf } from '../services/pdfExport';
import type { FinalTravelPlan, TripSummaryItem } from '../types/travel';

export function TripManagementPage() {
  const { tripId } = useParams<{ tripId: string }>();
  const navigate = useNavigate();

  const [savedTrips, setSavedTrips] = useState<TripSummaryItem[]>([]);
  const [plan, setPlan] = useState<FinalTravelPlan | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');

  const [departureDate, setDepartureDate] = useState('');
  const [returnDate, setReturnDate] = useState('');
  const [budget, setBudget] = useState<number>(0);
  const [selectedHotel, setSelectedHotel] = useState('');

  const [actDay, setActDay] = useState(1);
  const [actSlot, setActSlot] = useState<'morning' | 'afternoon' | 'evening'>('afternoon');
  const [actTitle, setActTitle] = useState('');
  const [actCost, setActCost] = useState(15);

  const loadData = async (targetId?: string) => {
    setLoading(true);
    try {
      const trips = await listTrips();
      setSavedTrips(trips);
      const idToLoad = targetId && targetId !== 'saved' ? targetId : trips[0]?.trip_id;
      if (idToLoad) {
        const data = await getTripPlan(idToLoad);
        if (data.status === 'completed') {
          setPlan(data);
          setDepartureDate(data.request.departure_date);
          setReturnDate(data.request.return_date);
          setBudget(data.request.total_budget);
          setSelectedHotel(data.hotel_plan.selected_hotel?.name || '');
        }
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData(tripId);
  }, [tripId]);

  const handleSaveSettings = async (regenerate: boolean) => {
    if (!plan) return;
    setSaving(true);
    setMessage('');
    try {
      const res = await updateTripPlan(plan.trip_id, {
        departure_date: departureDate,
        return_date: returnDate,
        total_budget: Number(budget),
        selected_hotel_name: selectedHotel,
        regenerate_itinerary: regenerate,
      });
      if ('regenerating' in res && res.regenerating) {
        navigate(`/agents/${plan.trip_id}`);
        return;
      }
      setPlan(res as FinalTravelPlan);
      setMessage('Trip settings & budget recalculated.');
    } catch (err) {
      setMessage(err instanceof Error ? err.message : 'Update failed');
    } finally {
      setSaving(false);
    }
  };

  const handleAddActivity = async () => {
    if (!plan || !actTitle.trim()) return;
    setSaving(true);
    try {
      const updated = (await updateTripPlan(plan.trip_id, {
        add_activity: {
          day_number: Number(actDay),
          time_of_day: actSlot,
          title: actTitle.trim(),
          estimated_cost: Number(actCost),
        },
      })) as FinalTravelPlan;
      setPlan(updated);
      setActTitle('');
      setMessage(`Added "${actTitle}" to Day ${actDay} (${actSlot}).`);
    } finally {
      setSaving(false);
    }
  };

  const handleRemoveActivity = async (dayNumber: number, title: string) => {
    if (!plan) return;
    setSaving(true);
    try {
      const updated = (await updateTripPlan(plan.trip_id, {
        remove_activity_day: dayNumber,
        remove_activity_title: title,
      })) as FinalTravelPlan;
      setPlan(updated);
      setMessage(`Removed "${title}" from Day ${dayNumber}.`);
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-[65vh] flex items-center justify-center">
        <Loader2 className="w-7 h-7 animate-spin text-[#42D6C3]" />
      </div>
    );
  }

  const inputClass =
    'w-full px-3.5 py-2.5 rounded-[12px] border border-[#101C2C]/15 bg-[#F5F7F6] text-sm text-[#101C2C] outline-none focus:border-[#42D6C3]';

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-28 pb-20 space-y-10">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div className="space-y-2">
          <div className="text-xs font-semibold uppercase tracking-[0.2em] text-[#84919C]">
            Trip Management
          </div>
          <h1 className="font-heading text-3xl sm:text-5xl font-bold text-[#101C2C] dark:text-white">
            My Trips &amp; Customization.
          </h1>
        </div>

        {plan && (
          <div className="flex flex-wrap gap-3">
            <Link
              to={`/results/${plan.trip_id}`}
              className="px-5 py-2.5 rounded-[14px] border border-[#101C2C]/15 bg-white text-sm font-semibold text-[#101C2C] hover:border-[#42D6C3]"
            >
              View Results
            </Link>
            <button
              onClick={() => downloadTravelPlanPdf(plan)}
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-[14px] bg-[#42D6C3] text-[#101C2C] text-sm font-heading font-bold cursor-pointer"
            >
              <Download className="w-4 h-4" /> Download PDF
            </button>
          </div>
        )}
      </div>

      {message && (
        <div className="flex items-center gap-2 p-4 rounded-[14px] bg-[#101C2C] text-white text-sm">
          <CheckCircle2 className="w-4 h-4 text-[#42D6C3] shrink-0" />
          <span>{message}</span>
        </div>
      )}

      <div className="grid lg:grid-cols-4 gap-8">
        {/* Saved Trips */}
        <aside className="space-y-3">
          <h2 className="font-heading font-semibold text-sm text-[#101C2C] flex items-center gap-2">
            <FolderOpen className="w-4 h-4 text-[#42D6C3]" /> Saved Journeys
          </h2>
          <div className="space-y-2.5">
            {savedTrips.length === 0 ? (
              <p className="text-xs text-[#84919C]">No saved trips yet.</p>
            ) : (
              savedTrips.map((t) => (
                <button
                  key={t.trip_id}
                  onClick={() => navigate(`/manage/${t.trip_id}`)}
                  className={`w-full text-left p-4 rounded-[16px] border text-xs transition-all cursor-pointer ${
                    plan?.trip_id === t.trip_id
                      ? 'bg-[#101C2C] text-white border-[#101C2C]'
                      : 'bg-white border-[#101C2C]/10 text-[#101C2C] hover:border-[#42D6C3]'
                  }`}
                >
                  <div className="font-heading font-bold text-sm">{t.destination}</div>
                  <div
                    className={`mt-1 ${
                      plan?.trip_id === t.trip_id ? 'text-[#42D6C3]' : 'text-[#84919C]'
                    }`}
                  >
                    {t.departure_date} · {t.currency} {t.total_budget}
                  </div>
                </button>
              ))
            )}
          </div>
        </aside>

        {/* Editor */}
        {plan ? (
          <div className="lg:col-span-3 space-y-6">
            <div className="rounded-[22px] bg-white border border-[#101C2C]/10 p-6 sm:p-8 shadow-sm space-y-6">
              <h2 className="font-heading text-lg font-bold text-[#101C2C]">
                Dates, Budget &amp; Accommodation
              </h2>
              <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <div className="space-y-1.5">
                  <label className="text-xs text-[#84919C] flex items-center gap-1">
                    <Calendar className="w-3.5 h-3.5 text-[#42D6C3]" /> Departure
                  </label>
                  <input
                    type="date"
                    value={departureDate}
                    onChange={(e) => setDepartureDate(e.target.value)}
                    className={inputClass}
                  />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs text-[#84919C] flex items-center gap-1">
                    <Calendar className="w-3.5 h-3.5 text-[#42D6C3]" /> Return
                  </label>
                  <input
                    type="date"
                    value={returnDate}
                    onChange={(e) => setReturnDate(e.target.value)}
                    className={inputClass}
                  />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs text-[#84919C] flex items-center gap-1">
                    <Wallet className="w-3.5 h-3.5 text-[#42D6C3]" /> Budget ({plan.request.currency})
                  </label>
                  <input
                    type="number"
                    value={budget}
                    onChange={(e) => setBudget(Number(e.target.value))}
                    className={inputClass}
                  />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs text-[#84919C] flex items-center gap-1">
                    <Building2 className="w-3.5 h-3.5 text-[#42D6C3]" /> Selected Stay
                  </label>
                  <select
                    value={selectedHotel}
                    onChange={(e) => setSelectedHotel(e.target.value)}
                    className={inputClass}
                  >
                    {plan.hotel_plan.recommended_hotels.map((h) => (
                      <option key={h.name} value={h.name}>
                        {h.name} ({plan.request.currency} {h.price_per_night.toFixed(0)}/n)
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-[#101C2C]/10">
                <div className="text-xs text-[#84919C]">
                  Estimated Total:{' '}
                  <span className="font-semibold text-[#101C2C]">
                    {plan.request.currency} {plan.budget_plan.total_estimated_cost.toLocaleString()}
                  </span>{' '}
                  ({plan.budget_plan.is_within_budget ? 'Within Budget' : 'Over Budget'})
                </div>
                <div className="flex flex-wrap gap-3">
                  <button
                    disabled={saving}
                    onClick={() => handleSaveSettings(false)}
                    className="px-4 py-2.5 rounded-[12px] border border-[#101C2C]/20 text-xs font-semibold text-[#101C2C] hover:border-[#42D6C3] disabled:opacity-50 cursor-pointer"
                  >
                    Save &amp; Recalculate
                  </button>
                  <button
                    disabled={saving}
                    onClick={() => handleSaveSettings(true)}
                    className="inline-flex items-center gap-1.5 px-5 py-2.5 rounded-[12px] bg-[#101C2C] text-white text-xs font-semibold hover:shadow-[0_0_20px_rgba(66,214,195,0.25)] disabled:opacity-50 cursor-pointer"
                  >
                    <RefreshCw className="w-3.5 h-3.5 text-[#42D6C3]" /> Regenerate Itinerary
                  </button>
                </div>
              </div>
            </div>

            {/* Customize Activities */}
            <div className="rounded-[22px] bg-white border border-[#101C2C]/10 p-6 sm:p-8 shadow-sm space-y-6">
              <h2 className="font-heading text-lg font-bold text-[#101C2C]">
                Customize Day-Wise Activities
              </h2>

              <div className="grid sm:grid-cols-5 gap-3 items-end">
                <div className="space-y-1">
                  <label className="text-xs text-[#84919C]">Day</label>
                  <select
                    value={actDay}
                    onChange={(e) => setActDay(Number(e.target.value))}
                    className={inputClass}
                  >
                    {plan.itinerary_plan.days.map((d) => (
                      <option key={d.day_number} value={d.day_number}>
                        Day {d.day_number}
                      </option>
                    ))}
                  </select>
                </div>
                <div className="space-y-1">
                  <label className="text-xs text-[#84919C]">Time</label>
                  <select
                    value={actSlot}
                    onChange={(e) =>
                      setActSlot(e.target.value as 'morning' | 'afternoon' | 'evening')
                    }
                    className={inputClass}
                  >
                    <option value="morning">Morning</option>
                    <option value="afternoon">Afternoon</option>
                    <option value="evening">Evening</option>
                  </select>
                </div>
                <div className="sm:col-span-2 space-y-1">
                  <label className="text-xs text-[#84919C]">Activity Title</label>
                  <input
                    type="text"
                    value={actTitle}
                    onChange={(e) => setActTitle(e.target.value)}
                    placeholder="e.g. Private Sunset Sail"
                    className={inputClass}
                  />
                </div>
                <div className="flex gap-2">
                  <input
                    type="number"
                    min={0}
                    value={actCost}
                    onChange={(e) => setActCost(Number(e.target.value))}
                    title="Estimated cost per person"
                    className="w-20 px-2.5 py-2.5 rounded-[12px] border border-[#101C2C]/15 bg-[#F5F7F6] text-sm"
                  />
                  <button
                    type="button"
                    disabled={saving || !actTitle.trim()}
                    onClick={handleAddActivity}
                    className="px-3.5 py-2.5 rounded-[12px] bg-[#101C2C] text-[#42D6C3] disabled:opacity-50 cursor-pointer"
                  >
                    <Plus className="w-4 h-4" />
                  </button>
                </div>
              </div>

              <div className="space-y-3 pt-2">
                {plan.itinerary_plan.days.map((day) => {
                  const allActs = [
                    ...day.morning_activities,
                    ...day.afternoon_activities,
                    ...day.evening_activities,
                  ];
                  return (
                    <div
                      key={day.day_number}
                      className="p-4 rounded-[16px] bg-[#F5F7F6] border border-[#101C2C]/10 space-y-2.5"
                    >
                      <div className="text-xs font-heading font-bold text-[#101C2C]">
                        Day {day.day_number} · {day.date}
                      </div>
                      <div className="flex flex-wrap gap-2">
                        {allActs.map((slot, idx) => (
                          <div
                            key={`${slot.title}-${idx}`}
                            className="inline-flex items-center gap-2 px-3 py-1.5 rounded-[10px] bg-white border border-[#101C2C]/10 text-xs"
                          >
                            <span className="text-[#84919C] uppercase text-[10px]">
                              {slot.time_of_day}
                            </span>
                            <span className="font-medium text-[#101C2C]">{slot.title}</span>
                            <button
                              onClick={() => handleRemoveActivity(day.day_number, slot.title)}
                              className="text-[#84919C] hover:text-[#101C2C] cursor-pointer"
                              title="Remove activity"
                            >
                              <Trash2 className="w-3.5 h-3.5" />
                            </button>
                          </div>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        ) : (
          <div className="lg:col-span-3 rounded-[22px] bg-white border border-[#101C2C]/10 p-12 text-center space-y-4">
            <p className="text-[#84919C]">
              Select a saved journey or design a new trip to manage it here.
            </p>
            <Link
              to="/plan"
              className="inline-flex items-center px-6 py-3 rounded-[14px] bg-[#101C2C] text-white text-sm font-semibold"
            >
              Design a Journey
            </Link>
          </div>
        )}
      </div>
    </div>
  );
}
