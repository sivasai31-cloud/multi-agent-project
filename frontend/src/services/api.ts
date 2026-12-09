import type {
  TripRequest,
  FinalTravelPlan,
  TripSummaryItem,
  IndiaDestinationItem,
} from '../types/travel';

const API_BASE = '/api';

export async function fetchIndiaStatesAndCategories(): Promise<{
  states: string[];
  categories: string[];
}> {
  const res = await fetch(`${API_BASE}/destinations/india/states`);
  if (!res.ok) throw new Error('Failed to load India states');
  return res.json();
}

export async function fetchIndiaDestinations(params: {
  state?: string;
  category?: string;
  search?: string;
  tag?: string;
}): Promise<IndiaDestinationItem[]> {
  const qs = new URLSearchParams();
  if (params.state && params.state !== 'All') qs.set('state', params.state);
  if (params.category && params.category !== 'All') qs.set('category', params.category);
  if (params.search) qs.set('search', params.search);
  if (params.tag && params.tag !== 'all') qs.set('tag', params.tag);
  const res = await fetch(`${API_BASE}/destinations/india?${qs.toString()}`);
  if (!res.ok) throw new Error('Failed to load India destinations');
  const data = await res.json();
  return data.destinations || [];
}

export async function startTripPlan(request: TripRequest): Promise<{ trip_id: string; status: string }> {
  const res = await fetch(`${API_BASE}/trips/plan`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to start trip planning');
  }
  return res.json();
}

export async function getTripPlan(tripId: string): Promise<FinalTravelPlan & { status: string }> {
  const res = await fetch(`${API_BASE}/trips/${tripId}`);
  if (!res.ok) {
    throw new Error('Failed to load trip plan');
  }
  return res.json();
}

export async function listTrips(): Promise<TripSummaryItem[]> {
  const res = await fetch(`${API_BASE}/trips`);
  if (!res.ok) {
    throw new Error('Failed to load saved trips');
  }
  const data = await res.json();
  return data.trips || [];
}

export async function updateTripPlan(
  tripId: string,
  payload: {
    departure_date?: string;
    return_date?: string;
    total_budget?: number;
    num_travelers?: number;
    selected_hotel_name?: string;
    add_activity?: {
      day_number: number;
      time_of_day: 'morning' | 'afternoon' | 'evening';
      title: string;
      description?: string;
      location_name?: string;
      duration_hours?: number;
      estimated_cost?: number;
      category?: string;
    };
    remove_activity_title?: string;
    remove_activity_day?: number;
    regenerate_itinerary?: boolean;
  }
): Promise<FinalTravelPlan | { trip_id: string; status: string; regenerating: boolean }> {
  const res = await fetch(`${API_BASE}/trips/${tripId}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to update trip plan');
  }
  return res.json();
}
