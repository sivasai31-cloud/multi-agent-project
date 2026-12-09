export interface TripRequest {
  starting_location: string;
  destination: string;
  destination_state?: string | null;
  additional_stops?: string[];
  departure_date: string;
  return_date: string;
  num_travelers: number;
  adults?: number;
  children?: number;
  total_budget: number;
  currency: string;
  travel_style: string;
  budget_category?: string;
  preferred_transport?: string;
  accommodation_preference: string;
  dietary_preference?: string;
  preferred_activities: string[];
}

export interface IndiaDestinationItem {
  name: string;
  state: string;
  description: string;
  categories: string[];
  best_season: string;
  recommended_duration: string;
  popular_attractions: string[];
  estimated_daily_inr: number;
  suitable_traveler_types: string[];
  latitude: number;
  longitude: number;
  image: string;
  regional_cuisine: string;
  regional_language: string;
  is_popular: boolean;
  is_hidden_gem: boolean;
  is_weekend_getaway: boolean;
  permit_required?: string | null;
  monsoon_advisory?: string;
  cultural_notes?: string;
}

export interface AttractionItem {
  name: string;
  category: string;
  description: string;
  latitude?: number | null;
  longitude?: number | null;
  estimated_cost: number;
  estimated_duration_hours: number;
  best_time_of_day: string;
  opening_hours?: string | null;
  source_label: string;
}

export interface WeatherSummary {
  summary: string;
  avg_temp_c?: number | null;
  min_temp_c?: number | null;
  max_temp_c?: number | null;
  precipitation_chance?: number | null;
  seasonal_suitability: string;
  source_label: string;
}

export interface IndiaAdvisories {
  is_india_trip: boolean;
  state: string;
  regional_language: string;
  regional_cuisine: string;
  permit_advisory?: string | null;
  monsoon_advisory?: string | null;
  cultural_notes?: string | null;
  timezone: string;
}

export interface TransportOptionSummary {
  starting_point: string;
  destination: string;
  estimated_distance_km?: number | null;
  estimated_duration_hours?: number | null;
  transport_type: string;
  estimated_cost: number;
  provider_link?: string | null;
  notes: string;
  data_source: string;
}

export interface DestinationAgentOutput {
  destination_name: string;
  country: string;
  latitude?: number | null;
  longitude?: number | null;
  summary: string;
  attractions: AttractionItem[];
  recommended_activities: string[];
  best_visiting_season: string;
  weather: WeatherSummary;
  estimated_local_travel_expenses: number;
  reasons: string[];
  india_advisories?: IndiaAdvisories | null;
  transport_summary?: TransportOptionSummary | null;
  data_source: string;
}

export interface HotelOption {
  name: string;
  location: string;
  latitude?: number | null;
  longitude?: number | null;
  price_per_night: number;
  total_accommodation_cost: number;
  rating?: number | null;
  rating_verified: boolean;
  amenities: string[];
  distance_from_attractions_km?: number | null;
  booking_link?: string | null;
  accommodation_type: string;
  data_source: string;
}

export interface HotelAgentOutput {
  recommended_hotels: HotelOption[];
  selected_hotel?: HotelOption | null;
  comparison_notes: string;
  data_source: string;
}

export interface BudgetBreakdown {
  total_budget: number;
  total_estimated_cost: number;
  transportation_budget: number;
  accommodation_budget: number;
  food_budget: number;
  activity_budget: number;
  local_transport_budget: number;
  entry_tickets_budget?: number;
  adventure_budget?: number;
  shopping_budget?: number;
  miscellaneous_expenses: number;
  emergency_reserve: number;
  remaining_budget: number;
  per_person_budget?: number;
  budget_per_day?: number;
  budget_category?: string;
  is_within_budget: boolean;
  cost_saving_alternatives: string[];
  notes: string;
  data_source: string;
}

export interface ActivitySlot {
  time_of_day: 'morning' | 'afternoon' | 'evening';
  title: string;
  description: string;
  location_name: string;
  latitude?: number | null;
  longitude?: number | null;
  duration_hours: number;
  estimated_cost: number;
  category: string;
  notes?: string | null;
}

export interface DayItinerary {
  day_number: number;
  date: string;
  theme: string;
  morning_activities: ActivitySlot[];
  afternoon_activities: ActivitySlot[];
  evening_activities: ActivitySlot[];
  food_recommendations: string[];
  travel_duration_minutes: number;
  estimated_daily_expenses: number;
  weather_note?: string | null;
}

export interface ItineraryAgentOutput {
  days: DayItinerary[];
  scheduling_notes: string[];
  data_source: string;
}

export interface AgentMessage {
  timestamp: string;
  sender: string;
  recipient: string;
  message_type: 'task' | 'finding' | 'revision_request' | 'reconciliation' | 'approval' | 'warning';
  content: string;
}

export interface AgentExecutionState {
  agent_name: string;
  role: string;
  responsibility: string;
  status: 'pending' | 'running' | 'revising' | 'completed' | 'error';
  progress: number;
  findings: string[];
  error?: string | null;
}

export interface FinalTravelPlan {
  trip_id: string;
  request: TripRequest;
  destination_plan: DestinationAgentOutput;
  hotel_plan: HotelAgentOutput;
  budget_plan: BudgetBreakdown;
  itinerary_plan: ItineraryAgentOutput;
  coordinator_summary: string;
  travel_recommendations: string[];
  agent_messages: AgentMessage[];
  agent_states: Record<string, AgentExecutionState>;
  revision_count: number;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface TripSummaryItem {
  trip_id: string;
  status: string;
  destination: string;
  starting_location: string;
  departure_date: string;
  return_date: string;
  total_budget: number;
  currency: string;
  num_travelers: number;
  created_at: string;
}
