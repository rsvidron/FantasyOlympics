export interface User {
  id: number;
  email: string;
  name: string;
  role: 'admin' | 'user';
  created_at?: string;
}

export interface Tournament {
  id: number;
  name: string;
  description: string;
  status: 'setup' | 'active' | 'completed';
  max_participants: number;
  created_by: number;
  created_by_name: string;
  created_at: string;
  participants?: Participant[];
  matches?: Match[];
}

export interface Participant {
  id: number;
  tournament_id: number;
  user_id: number;
  team_name: string;
  seed: number;
  user_name: string;
}

export interface Match {
  id: number;
  tournament_id: number;
  round: number;
  match_number: number;
  participant1_id: number;
  participant2_id: number;
  winner_id?: number;
  rules: string;
  status: 'scheduled' | 'in_progress' | 'completed';
  scheduled_time?: string;
  completed_time?: string;
  participant1_name?: string;
  participant2_name?: string;
  winner_name?: string;
}

export interface GameRule {
  id: number;
  name: string;
  description: string;
  rules_json: string;
  created_by: number;
  is_template: boolean;
}

export interface AuthState {
  user: User | null;
  token: string | null;
  loading: boolean;
}