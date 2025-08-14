import React, { useState } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { Tournament, Match } from '../../types';
import { Trophy, Crown, CheckCircle } from 'lucide-react';
import { API_ENDPOINTS } from '../../config/api';

interface TournamentBracketProps {
  tournament: Tournament;
  onMatchUpdate: () => void;
}

export const TournamentBracket: React.FC<TournamentBracketProps> = ({ 
  tournament, 
  onMatchUpdate 
}) => {
  const { token } = useAuth();
  const [updating, setUpdating] = useState<number | null>(null);
  const [recentlyUpdated, setRecentlyUpdated] = useState<number | null>(null);

  const updateMatchWinner = async (matchId: number, winnerId: number) => {
    setUpdating(matchId);
    try {
      const response = await fetch(API_ENDPOINTS.MATCH_WINNER(matchId), {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({ winnerId }),
      });

      if (response.ok) {
        setRecentlyUpdated(matchId);
        onMatchUpdate();
        
        // Clear the success indicator after 2 seconds
        setTimeout(() => setRecentlyUpdated(null), 2000);
      }
    } catch (error) {
      console.error('Error updating match winner:', error);
    } finally {
      setUpdating(null);
    }
  };

  if (!tournament.matches || tournament.matches.length === 0) {
    return null;
  }

  const rounds = Math.max(...tournament.matches.map(m => m.round));
  const matchesByRound: { [key: number]: Match[] } = {};

  // Group matches by round
  tournament.matches.forEach(match => {
    if (!matchesByRound[match.round]) {
      matchesByRound[match.round] = [];
    }
    matchesByRound[match.round].push(match);
  });

  const getRoundName = (round: number) => {
    const remaining = Math.pow(2, rounds - round + 1);
    if (remaining === 2) return 'Final';
    if (remaining === 4) return 'Semi-Final';
    if (remaining === 8) return 'Quarter-Final';
    return `Round ${round}`;
  };

  return (
    <div className="space-y-8">
      <div className="text-center">
        <h3 className="text-2xl font-bold text-gray-900 mb-2">Tournament Bracket</h3>
        <p className="text-gray-600">Click on a team to select the winner and advance to the next round</p>
      </div>

      <div className="overflow-x-auto">
        <div className="flex space-x-8 min-w-max">
          {Array.from({ length: rounds }, (_, i) => i + 1).map(round => (
            <div key={round} className="space-y-6">
              <div className="text-center">
                <h4 className="text-lg font-semibold text-gray-800 mb-4">
                  {getRoundName(round)}
                </h4>
              </div>
              
              <div className="space-y-4">
                {matchesByRound[round]?.map(match => (
                  <div
                    key={match.id}
                    className={`bg-white border border-gray-200 rounded-lg overflow-hidden shadow-sm min-w-64 transition-all duration-300 ${
                      recentlyUpdated === match.id ? 'ring-2 ring-green-400 shadow-lg' : ''
                    }`}
                  >
                    <div className="px-4 py-2 bg-gray-50 border-b flex items-center justify-between">
                      <div className="text-sm font-medium text-gray-600">
                        Match {match.match_number}
                      </div>
                      {recentlyUpdated === match.id && (
                        <CheckCircle className="w-4 h-4 text-green-500" />
                      )}
                      {match.status === 'completed' && recentlyUpdated !== match.id && (
                        <div className="text-xs px-2 py-1 bg-green-100 text-green-800 rounded">
                          Complete
                        </div>
                      )}
                    </div>
                    
                    <div className="divide-y">
                      {/* Participant 1 */}
                      <div
                        className={`p-3 transition duration-200 ${
                          match.winner_id === match.participant1_id
                            ? 'bg-green-100 border-l-4 border-green-500'
                            : match.participant1_name && match.status !== 'completed'
                            ? 'hover:bg-gray-50 cursor-pointer'
                            : match.participant1_name
                            ? 'bg-gray-50'
                            : 'bg-gray-100 text-gray-400'
                        } ${updating === match.id ? 'opacity-50' : ''}`}
                        onClick={() => {
                          if (match.participant1_id && match.status !== 'completed' && updating !== match.id) {
                            updateMatchWinner(match.id, match.participant1_id);
                          }
                        }}
                      >
                        <div className="flex items-center justify-between">
                          <span className="font-medium">
                            {match.participant1_name || 'TBD'}
                          </span>
                          {match.winner_id === match.participant1_id && (
                            <Crown className="w-5 h-5 text-gold-500" />
                          )}
                        </div>
                      </div>

                      {/* Participant 2 */}
                      <div
                        className={`p-3 transition duration-200 ${
                          match.winner_id === match.participant2_id
                            ? 'bg-green-100 border-l-4 border-green-500'
                            : match.participant2_name && match.status !== 'completed'
                            ? 'hover:bg-gray-50 cursor-pointer'
                            : match.participant2_name
                            ? 'bg-gray-50'
                            : 'bg-gray-100 text-gray-400'
                        } ${updating === match.id ? 'opacity-50' : ''}`}
                        onClick={() => {
                          if (match.participant2_id && match.status !== 'completed' && updating !== match.id) {
                            updateMatchWinner(match.id, match.participant2_id);
                          }
                        }}
                      >
                        <div className="flex items-center justify-between">
                          <span className="font-medium">
                            {match.participant2_name || 'TBD'}
                          </span>
                          {match.winner_id === match.participant2_id && (
                            <Crown className="w-5 h-5 text-gold-500" />
                          )}
                        </div>
                      </div>
                    </div>

                    {match.rules && (
                      <div className="px-4 py-2 bg-blue-50 border-t">
                        <div className="text-xs text-blue-600">{match.rules}</div>
                      </div>
                    )}
                    
                    {updating === match.id && (
                      <div className="px-4 py-2 bg-yellow-50 border-t">
                        <div className="text-xs text-yellow-700 text-center">
                          Updating bracket...
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Tournament Winner */}
      {tournament.matches.some(m => m.round === rounds && m.winner_id) && (
        <div className="text-center py-8 bg-gradient-to-r from-gold-50 to-yellow-50 rounded-lg">
          <Trophy className="w-16 h-16 text-gold-500 mx-auto mb-4" />
          <h3 className="text-2xl font-bold text-gray-900 mb-2">Tournament Champion</h3>
          <div className="text-xl font-semibold text-gold-600">
            {tournament.matches.find(m => m.round === rounds && m.winner_id)?.winner_name}
          </div>
        </div>
      )}
    </div>
  );
};