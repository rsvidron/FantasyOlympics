// API Configuration
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:3001';

export const API_ENDPOINTS = {
  // Auth endpoints
  LOGIN: `${API_BASE_URL}/api/auth/login`,
  REGISTER: `${API_BASE_URL}/api/auth/register`,
  USER_ME: `${API_BASE_URL}/api/users/me`,
  
  // Yahoo OAuth endpoints
  YAHOO_OAUTH_START: `${API_BASE_URL}/api/auth/yahoo/start`,
  YAHOO_OAUTH_CALLBACK: `${API_BASE_URL}/api/auth/yahoo/callback`,
  
  // User management
  USERS: `${API_BASE_URL}/api/users`,
  
  // Tournament endpoints
  TOURNAMENTS: `${API_BASE_URL}/api/tournaments`,
  TOURNAMENT_DETAIL: (id: string | number) => `${API_BASE_URL}/api/tournaments/${id}`,
  TOURNAMENT_PARTICIPANTS: (id: string | number) => `${API_BASE_URL}/api/tournaments/${id}/participants`,
  TOURNAMENT_BRACKET: (id: string | number) => `${API_BASE_URL}/api/tournaments/${id}/generate-bracket`,
  
  // Match endpoints
  MATCH_WINNER: (id: string | number) => `${API_BASE_URL}/api/matches/${id}/winner`,
  
  // Game rules endpoints
  GAME_RULES: `${API_BASE_URL}/api/game-rules`,
} as const;

export default API_BASE_URL; 