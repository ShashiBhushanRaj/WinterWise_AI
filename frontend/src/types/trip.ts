export interface Activity {
  id: number;
  name: string;
  description: string | null;
  activity_date: string | null;
  category: string;
}

export interface Destination {
  id: number;
  name: string;
  country: string;
  arrival_date: string | null;
  departure_date: string | null;
  latitude: number | null;
  longitude: number | null;
  sequence: number;
  activities: Activity[];
}

export interface Trip {
  id: number;
  title: string;
  description: string | null;
  start_date: string;
  end_date: string;
  travellers_count: number;
  budget: number | null;
  status: string;
  is_archived: boolean;
  created_at: string;
  updated_at: string;
  destinations: Destination[];
}

export interface ActivityInput {
  name: string;
  description: string | null;
  activity_date: string | null;
  category: string;
}

export interface DestinationInput {
  name: string;
  country: string;
  arrival_date: string | null;
  departure_date: string | null;
  latitude: number | null;
  longitude: number | null;
  sequence: number;
  activities: ActivityInput[];
}

export interface TripCreateInput {
  title: string;
  description: string | null;
  start_date: string;
  end_date: string;
  travellers_count: number;
  budget: number | null;
  destinations: DestinationInput[];
}

export interface TripUpdateInput {
  title?: string;
  description?: string | null;
  start_date?: string;
  end_date?: string;
  travellers_count?: number;
  budget?: number | null;
  is_archived?: boolean;
}
