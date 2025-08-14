import React, { useState, useEffect } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { Tournament, Match, Participant } from '../../types';
import { ArrowLeft, Users, Plus, Trophy, Play } from 'lucide-react';
import { TournamentBracket } from './TournamentBracket';

interface TournamentDetailProps {
  tournament: Tournament;
  onBack: () => void;
}

export const TournamentDetail: React.FC<TournamentDetailProps> = ({ tournament, onBack }) => {
  const [tournamentData, setTournamentData] = useState<Tournament | null>(null);
  const [loading, setLoading] = useState(true);
  const [teamName, setTeamName] = useState('');
  const [showAddTeam, setShowAddTeam] = useState(false);
  const { token, user } = useAuth();

  useEffect(() => {
    fetchTournamentDetails();
  }, [tournament.id]);

  const fetchTournamentDetails = async () => {
    try {
      const response = await fetch(`http://localhost:3001/api/tournaments/${tournament.id}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        setTournamentData(data);
      }
    } catch (error) {
      console.error('Error fetching tournament details:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAddParticipant = async (e: React.FormEvent) => {
    e.preventDefault();
    
    try {
      const response = await fetch(`http://localhost:3001/api/tournaments/${tournament.id}/participants`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({ teamName }),
      });

      if (response.ok) {
        setTeamName('');
        setShowAddTeam(false);
        fetchTournamentDetails();
      }
    } catch (error) {
      console.error('Error adding participant:', error);
    }
  };

  const handleGenerateBracket = async () => {
    try {
      const response = await fetch(`http://localhost:3001/api/tournaments/${tournament.id}/generate-bracket`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.ok) {
        fetchTournamentDetails();
      }
    } catch (error) {
      console.error('Error generating bracket:', error);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (!tournamentData) {
    return <div>Tournament not found</div>;
  }

  const canJoin = tournamentData.participants && tournamentData.participants.length < tournamentData.max_participants;
  const hasMatches = tournamentData.matches && tournamentData.matches.length > 0;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <button
          onClick={onBack}
          className="flex items-center text-gray-600 hover:text-gray-900 transition duration-200"
        >
          <ArrowLeft className="w-5 h-5 mr-2" />
          Back to Tournaments
        </button>
      </div>

      <div className="bg-white rounded-lg shadow-lg p-6">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center">
            <Trophy className="w-8 h-8 text-gold-500 mr-3" />
            <div>
              <h1 className="text-3xl font-bold text-gray-900">{tournamentData.name}</h1>
              <p className="text-gray-600">{tournamentData.description}</p>
            </div>
          </div>
          <span className={`px-4 py-2 rounded-full text-sm font-medium ${
            tournamentData.status === 'active' 
              ? 'bg-green-100 text-green-800'
              : tournamentData.status === 'completed'
              ? 'bg-gray-100 text-gray-800'
              : 'bg-yellow-100 text-yellow-800'
          }`}>
            {tournamentData.status.charAt(0).toUpperCase() + tournamentData.status.slice(1)}
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="bg-blue-50 p-4 rounded-lg">
            <div className="flex items-center">
              <Users className="w-6 h-6 text-blue-600 mr-2" />
              <div>
                <div className="text-2xl font-bold text-blue-900">
                  {tournamentData.participants?.length || 0}
                </div>
                <div className="text-sm text-blue-600">
                  of {tournamentData.max_participants} Teams
                </div>
              </div>
            </div>
          </div>

          <div className="bg-green-50 p-4 rounded-lg">
            <div className="flex items-center">
              <Trophy className="w-6 h-6 text-green-600 mr-2" />
              <div>
                <div className="text-2xl font-bold text-green-900">
                  {tournamentData.matches?.filter(m => m.status === 'completed').length || 0}
                </div>
                <div className="text-sm text-green-600">
                  Completed Matches
                </div>
              </div>
            </div>
          </div>

          <div className="bg-gold-50 p-4 rounded-lg">
            <div className="flex items-center">
              <Play className="w-6 h-6 text-gold-600 mr-2" />
              <div>
                <div className="text-2xl font-bold text-gold-900">
                  {Math.ceil(Math.log2(tournamentData.max_participants))}
                </div>
                <div className="text-sm text-gold-600">
                  Total Rounds
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="flex flex-wrap gap-4 mb-6">
          {canJoin && (
            <button
              onClick={() => setShowAddTeam(true)}
              className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition duration-200"
            >
              <Plus className="w-4 h-4 mr-2" />
              Join Tournament
            </button>
          )}

          {tournamentData.participants && tournamentData.participants.length >= 2 && !hasMatches && (
            <button
              onClick={handleGenerateBracket}
              className="flex items-center px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition duration-200"
            >
              <Trophy className="w-4 h-4 mr-2" />
              Generate Bracket
            </button>
          )}
        </div>

        {showAddTeam && (
          <div className="bg-gray-50 p-4 rounded-lg mb-6">
            <form onSubmit={handleAddParticipant} className="flex space-x-4">
              <input
                type="text"
                value={teamName}
                onChange={(e) => setTeamName(e.target.value)}
                placeholder="Enter your team name"
                className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                required
              />
              <button
                type="submit"
                className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition duration-200"
              >
                Add Team
              </button>
              <button
                type="button"
                onClick={() => setShowAddTeam(false)}
                className="px-6 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition duration-200"
              >
                Cancel
              </button>
            </form>
          </div>
        )}

        {hasMatches ? (
          <TournamentBracket 
            tournament={tournamentData}
            onMatchUpdate={fetchTournamentDetails}
          />
        ) : (
          <div className="text-center py-8">
            <Trophy className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-xl font-medium text-gray-900 mb-2">
              {tournamentData.participants && tournamentData.participants.length < 2 
                ? 'Waiting for participants'
                : 'Ready to generate bracket'
              }
            </h3>
            <p className="text-gray-600">
              {tournamentData.participants && tournamentData.participants.length < 2 
                ? 'Need at least 2 teams to create a tournament bracket'
                : 'Click "Generate Bracket" to start the tournament'
              }
            </p>
          </div>
        )}
      </div>
    </div>
  );
};