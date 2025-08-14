import React, { useState, useEffect } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { Tournament } from '../../types';
import { Trophy, Users, Calendar, TrendingUp, Award, Target } from 'lucide-react';

export const Dashboard: React.FC = () => {
  const [tournaments, setTournaments] = useState<Tournament[]>([]);
  const [loading, setLoading] = useState(true);
  const { token, user } = useAuth();

  useEffect(() => {
    fetchDashboardData();
  }, [token]);

  const fetchDashboardData = async () => {
    try {
      const response = await fetch('http://localhost:3001/api/tournaments', {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        setTournaments(data);
      }
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  const activeTournaments = tournaments.filter(t => t.status === 'active');
  const completedTournaments = tournaments.filter(t => t.status === 'completed');
  const upcomingTournaments = tournaments.filter(t => t.status === 'setup');

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">
          Welcome back, {user?.name}!
        </h1>
        <p className="text-gray-600 mt-2">
          Here's what's happening in your Fantasy Olympics
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white rounded-lg shadow-md p-6">
          <div className="flex items-center">
            <div className="p-3 rounded-full bg-blue-100">
              <Trophy className="w-6 h-6 text-blue-600" />
            </div>
            <div className="ml-4">
              <div className="text-2xl font-bold text-gray-900">{tournaments.length}</div>
              <div className="text-sm text-gray-600">Total Tournaments</div>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6">
          <div className="flex items-center">
            <div className="p-3 rounded-full bg-green-100">
              <TrendingUp className="w-6 h-6 text-green-600" />
            </div>
            <div className="ml-4">
              <div className="text-2xl font-bold text-gray-900">{activeTournaments.length}</div>
              <div className="text-sm text-gray-600">Active Tournaments</div>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6">
          <div className="flex items-center">
            <div className="p-3 rounded-full bg-gold-100">
              <Award className="w-6 h-6 text-gold-600" />
            </div>
            <div className="ml-4">
              <div className="text-2xl font-bold text-gray-900">{completedTournaments.length}</div>
              <div className="text-sm text-gray-600">Completed</div>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6">
          <div className="flex items-center">
            <div className="p-3 rounded-full bg-purple-100">
              <Target className="w-6 h-6 text-purple-600" />
            </div>
            <div className="ml-4">
              <div className="text-2xl font-bold text-gray-900">{upcomingTournaments.length}</div>
              <div className="text-sm text-gray-600">Upcoming</div>
            </div>
          </div>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Active Tournaments</h2>
          {activeTournaments.length > 0 ? (
            <div className="space-y-4">
              {activeTournaments.slice(0, 3).map(tournament => (
                <div key={tournament.id} className="flex items-center p-3 bg-gray-50 rounded-lg">
                  <Trophy className="w-5 h-5 text-gold-500 mr-3" />
                  <div className="flex-1">
                    <div className="font-medium text-gray-900">{tournament.name}</div>
                    <div className="text-sm text-gray-600">
                      Created by {tournament.created_by_name}
                    </div>
                  </div>
                  <span className="px-2 py-1 bg-green-100 text-green-800 text-xs font-medium rounded-full">
                    Active
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <Trophy className="w-12 h-12 text-gray-300 mx-auto mb-3" />
              <p className="text-gray-600">No active tournaments</p>
            </div>
          )}
        </div>

        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Recent Tournaments</h2>
          {tournaments.length > 0 ? (
            <div className="space-y-4">
              {tournaments.slice(0, 3).map(tournament => (
                <div key={tournament.id} className="flex items-center p-3 bg-gray-50 rounded-lg">
                  <Trophy className="w-5 h-5 text-blue-500 mr-3" />
                  <div className="flex-1">
                    <div className="font-medium text-gray-900">{tournament.name}</div>
                    <div className="text-sm text-gray-600">
                      {new Date(tournament.created_at).toLocaleDateString()}
                    </div>
                  </div>
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                    tournament.status === 'active' 
                      ? 'bg-green-100 text-green-800'
                      : tournament.status === 'completed'
                      ? 'bg-gray-100 text-gray-800'
                      : 'bg-yellow-100 text-yellow-800'
                  }`}>
                    {tournament.status.charAt(0).toUpperCase() + tournament.status.slice(1)}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <Calendar className="w-12 h-12 text-gray-300 mx-auto mb-3" />
              <p className="text-gray-600">No tournaments yet</p>
            </div>
          )}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="bg-gradient-to-r from-blue-600 to-purple-600 rounded-lg p-6 text-white">
        <h2 className="text-2xl font-bold mb-2">Ready to compete?</h2>
        <p className="text-blue-100 mb-4">
          Create a new tournament or join an existing one to start your Fantasy Olympics journey!
        </p>
        <div className="flex space-x-4">
          <button className="px-6 py-2 bg-white text-blue-600 rounded-lg font-medium hover:bg-gray-100 transition duration-200">
            Create Tournament
          </button>
          <button className="px-6 py-2 border border-white text-white rounded-lg font-medium hover:bg-white hover:text-blue-600 transition duration-200">
            Browse Tournaments
          </button>
        </div>
      </div>
    </div>
  );
};