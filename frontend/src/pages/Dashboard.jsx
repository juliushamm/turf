import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { MapPin, Trophy, Users, Activity } from 'lucide-react';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:3000';

// Miami neighborhoods with coordinates for visualization
const MIAMI_NEIGHBORHOODS = [
  { id: 'wynwood', name: 'Wynwood', x: 30, y: 40, controlledBy: 'club_1', contestedBy: ['club_2'], runs: 145 },
  { id: 'brickell', name: 'Brickell', x: 45, y: 55, controlledBy: 'club_2', contestedBy: [], runs: 98 },
  { id: 'south_beach', name: 'South Beach', x: 70, y: 70, controlledBy: 'club_1', contestedBy: ['club_3'], runs: 203 },
  { id: 'coral_gables', name: 'Coral Gables', x: 25, y: 75, controlledBy: 'club_3', contestedBy: ['club_1'], runs: 87 },
  { id: 'coconut_grove', name: 'Coconut Grove', x: 35, y: 80, controlledBy: 'club_2', contestedBy: [], runs: 112 },
  { id: 'midtown', name: 'Midtown', x: 40, y: 35, controlledBy: 'club_1', contestedBy: ['club_2', 'club_3'], runs: 167 },
  { id: 'design_district', name: 'Design District', x: 35, y: 30, controlledBy: null, contestedBy: ['club_1', 'club_2'], runs: 45 },
  { id: 'little_havana', name: 'Little Havana', x: 20, y: 60, controlledBy: 'club_3', contestedBy: [], runs: 76 },
  { id: 'edgewater', name: 'Edgewater', x: 50, y: 40, controlledBy: 'club_2', contestedBy: ['club_1'], runs: 134 },
  { id: 'downtown', name: 'Downtown', x: 48, y: 50, controlledBy: 'club_1', contestedBy: ['club_2', 'club_3'], runs: 189 },
];

const CLUBS = {
  club_1: { name: 'Miami Runners', color: '#f97316', memberCount: 234 },
  club_2: { name: 'Ocean Striders', color: '#3b82f6', memberCount: 198 },
  club_3: { name: 'Sunshine Squad', color: '#eab308', memberCount: 156 },
};

export default function Dashboard() {
  const [user, setUser] = useState(null);
  const [selectedNeighborhood, setSelectedNeighborhood] = useState(null);
  const [neighborhoods, setNeighborhoods] = useState(MIAMI_NEIGHBORHOODS);
  const navigate = useNavigate();

  useEffect(() => {
    const storedUser = localStorage.getItem('strava_user');
    if (!storedUser) {
      navigate('/');
      return;
    }
    setUser(JSON.parse(storedUser));
  }, [navigate]);

  const handleLogout = () => {
    localStorage.removeItem('strava_user');
    navigate('/');
  };

  const getNeighborhoodColor = (neighborhood) => {
    if (!neighborhood.controlledBy) return '#e5e7eb';
    return CLUBS[neighborhood.controlledBy].color;
  };

  const getNeighborhoodOpacity = (neighborhood) => {
    if (neighborhood.contestedBy.length > 0) return 0.6;
    return 0.9;
  };

  if (!user) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-600"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Navigation */}
      <nav className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center gap-3">
              <div className="bg-orange-600 p-2 rounded-lg">
                <MapPin className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">Turf Runner</h1>
                <p className="text-xs text-gray-500">Miami Territory Control</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <div className="text-right">
                <p className="text-sm font-medium text-gray-900">{user.name}</p>
                <p className="text-xs text-gray-500">Miami Runners</p>
              </div>
              <button
                onClick={handleLogout}
                className="bg-gray-100 hover:bg-gray-200 text-gray-700 px-4 py-2 rounded-lg transition duration-200 text-sm font-medium"
              >
                Logout
              </button>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Side - Stats & Club Info */}
          <div className="lg:col-span-1 space-y-6">
            {/* Your Club Card */}
            <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-orange-600">
              <div className="flex items-center gap-3 mb-4">
                <div className="bg-orange-100 p-2 rounded-lg">
                  <Users className="w-5 h-5 text-orange-600" />
                </div>
                <div>
                  <h3 className="text-lg font-bold text-gray-900">Your Club</h3>
                  <p className="text-sm text-gray-500">Miami Runners</p>
                </div>
              </div>
              <div className="space-y-3">
                <div className="flex justify-between items-center">
                  <span className="text-sm text-gray-600">Members</span>
                  <span className="text-lg font-bold text-gray-900">234</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm text-gray-600">Territories</span>
                  <span className="text-lg font-bold text-orange-600">6</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm text-gray-600">Total Runs</span>
                  <span className="text-lg font-bold text-gray-900">1,038</span>
                </div>
              </div>
            </div>

            {/* Leaderboard */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <div className="flex items-center gap-2 mb-4">
                <Trophy className="w-5 h-5 text-yellow-600" />
                <h3 className="text-lg font-bold text-gray-900">Club Rankings</h3>
              </div>
              <div className="space-y-3">
                {Object.entries(CLUBS).map(([id, club], index) => (
                  <div key={id} className="flex items-center gap-3 p-3 rounded-lg bg-gray-50">
                    <div className="text-lg font-bold text-gray-500 w-6">#{index + 1}</div>
                    <div
                      className="w-3 h-3 rounded-full"
                      style={{ backgroundColor: club.color }}
                    ></div>
                    <div className="flex-1">
                      <p className="text-sm font-semibold text-gray-900">{club.name}</p>
                      <p className="text-xs text-gray-500">{club.memberCount} members</p>
                    </div>
                    <div className="text-right">
                      <p className="text-sm font-bold text-gray-900">
                        {neighborhoods.filter(n => n.controlledBy === id).length}
                      </p>
                      <p className="text-xs text-gray-500">zones</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Legend */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h3 className="text-sm font-bold text-gray-900 mb-3">Legend</h3>
              <div className="space-y-2">
                <div className="flex items-center gap-2 text-xs">
                  <div className="w-4 h-4 rounded bg-orange-600"></div>
                  <span className="text-gray-600">Controlled Territory</span>
                </div>
                <div className="flex items-center gap-2 text-xs">
                  <div className="w-4 h-4 rounded bg-orange-600 opacity-60"></div>
                  <span className="text-gray-600">Contested Territory</span>
                </div>
                <div className="flex items-center gap-2 text-xs">
                  <div className="w-4 h-4 rounded bg-gray-300"></div>
                  <span className="text-gray-600">Neutral Territory</span>
                </div>
              </div>
            </div>
          </div>

          {/* Right Side - Map */}
          <div className="lg:col-span-2 space-y-6">
            {/* Map Container */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4 flex items-center gap-2">
                <MapPin className="w-5 h-5 text-orange-600" />
                Miami Territory Map
              </h2>
              
              {/* SVG Map */}
              <div className="relative bg-gradient-to-br from-blue-50 to-green-50 rounded-lg p-8 aspect-square">
                <svg viewBox="0 0 100 100" className="w-full h-full">
                  {/* Draw territories */}
                  {neighborhoods.map((neighborhood) => (
                    <g key={neighborhood.id}>
                      <circle
                        cx={neighborhood.x}
                        cy={neighborhood.y}
                        r="8"
                        fill={getNeighborhoodColor(neighborhood)}
                        opacity={getNeighborhoodOpacity(neighborhood)}
                        stroke={neighborhood.contestedBy.length > 0 ? '#ef4444' : '#fff'}
                        strokeWidth="0.5"
                        className="cursor-pointer transition-all hover:r-10"
                        onClick={() => setSelectedNeighborhood(neighborhood)}
                        style={{
                          filter: selectedNeighborhood?.id === neighborhood.id ? 'brightness(1.2)' : 'none',
                          transform: selectedNeighborhood?.id === neighborhood.id ? 'scale(1.1)' : 'scale(1)',
                        }}
                      />
                      {/* Contested indicator */}
                      {neighborhood.contestedBy.length > 0 && (
                        <circle
                          cx={neighborhood.x}
                          cy={neighborhood.y}
                          r="10"
                          fill="none"
                          stroke="#ef4444"
                          strokeWidth="0.3"
                          strokeDasharray="1,1"
                          opacity="0.6"
                        />
                      )}
                    </g>
                  ))}
                </svg>

                {/* Floating labels */}
                {neighborhoods.map((neighborhood) => (
                  <div
                    key={`label-${neighborhood.id}`}
                    className="absolute text-xs font-semibold text-gray-700 pointer-events-none"
                    style={{
                      left: `${neighborhood.x}%`,
                      top: `${neighborhood.y - 12}%`,
                      transform: 'translate(-50%, -50%)',
                    }}
                  >
                    {neighborhood.name}
                  </div>
                ))}
              </div>
            </div>

            {/* Neighborhood Detail */}
            {selectedNeighborhood && (
              <div className="bg-white rounded-lg shadow-md p-6 border-l-4" 
                   style={{ borderColor: getNeighborhoodColor(selectedNeighborhood) }}>
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h3 className="text-xl font-bold text-gray-900">{selectedNeighborhood.name}</h3>
                    {selectedNeighborhood.controlledBy ? (
                      <p className="text-sm text-gray-600">
                        Controlled by{' '}
                        <span className="font-semibold" style={{ color: CLUBS[selectedNeighborhood.controlledBy].color }}>
                          {CLUBS[selectedNeighborhood.controlledBy].name}
                        </span>
                      </p>
                    ) : (
                      <p className="text-sm text-gray-600">Neutral Territory</p>
                    )}
                  </div>
                  <button
                    onClick={() => setSelectedNeighborhood(null)}
                    className="text-gray-400 hover:text-gray-600"
                  >
                    ✕
                  </button>
                </div>

                <div className="grid grid-cols-3 gap-4 mb-4">
                  <div className="bg-gray-50 rounded-lg p-3 text-center">
                    <Activity className="w-5 h-5 text-orange-600 mx-auto mb-1" />
                    <p className="text-2xl font-bold text-gray-900">{selectedNeighborhood.runs}</p>
                    <p className="text-xs text-gray-500">Total Runs</p>
                  </div>
                  <div className="bg-gray-50 rounded-lg p-3 text-center">
                    <Users className="w-5 h-5 text-blue-600 mx-auto mb-1" />
                    <p className="text-2xl font-bold text-gray-900">
                      {selectedNeighborhood.contestedBy.length + 1}
                    </p>
                    <p className="text-xs text-gray-500">Active Clubs</p>
                  </div>
                  <div className="bg-gray-50 rounded-lg p-3 text-center">
                    <Trophy className="w-5 h-5 text-yellow-600 mx-auto mb-1" />
                    <p className="text-2xl font-bold text-gray-900">
                      {selectedNeighborhood.controlledBy ? '1st' : '-'}
                    </p>
                    <p className="text-xs text-gray-500">Leader</p>
                  </div>
                </div>

                {selectedNeighborhood.contestedBy.length > 0 && (
                  <div className="mt-4">
                    <p className="text-sm font-semibold text-gray-700 mb-2">Challenging Clubs:</p>
                    <div className="space-y-2">
                      {selectedNeighborhood.contestedBy.map((clubId) => (
                        <div key={clubId} className="flex items-center gap-2 text-sm">
                          <div
                            className="w-3 h-3 rounded-full"
                            style={{ backgroundColor: CLUBS[clubId].color }}
                          ></div>
                          <span className="text-gray-700">{CLUBS[clubId].name}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                <button className="w-full mt-4 bg-orange-600 hover:bg-orange-700 text-white font-semibold py-2 px-4 rounded-lg transition duration-200">
                  View Detailed Stats
                </button>
              </div>
            )}

            {/* Activity Feed */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
                <Activity className="w-5 h-5 text-orange-600" />
                Recent Territory Activity
              </h3>
              <div className="space-y-3">
                <div className="flex items-start gap-3 p-3 rounded-lg bg-orange-50 border-l-2 border-orange-600">
                  <div className="text-xl">🏃</div>
                  <div className="flex-1">
                    <p className="text-sm text-gray-900">
                      <span className="font-semibold">Miami Runners</span> defended{' '}
                      <span className="font-semibold">Downtown</span>
                    </p>
                    <p className="text-xs text-gray-500">15 runs completed • 2 hours ago</p>
                  </div>
                </div>
                
                <div className="flex items-start gap-3 p-3 rounded-lg bg-blue-50 border-l-2 border-blue-600">
                  <div className="text-xl">⚔️</div>
                  <div className="flex-1">
                    <p className="text-sm text-gray-900">
                      <span className="font-semibold">Ocean Striders</span> is challenging for{' '}
                      <span className="font-semibold">Wynwood</span>
                    </p>
                    <p className="text-xs text-gray-500">8 runs completed • 5 hours ago</p>
                  </div>
                </div>
                
                <div className="flex items-start gap-3 p-3 rounded-lg bg-yellow-50 border-l-2 border-yellow-600">
                  <div className="text-xl">👑</div>
                  <div className="flex-1">
                    <p className="text-sm text-gray-900">
                      <span className="font-semibold">Sunshine Squad</span> captured{' '}
                      <span className="font-semibold">Little Havana</span>
                    </p>
                    <p className="text-xs text-gray-500">23 runs completed • 1 day ago</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}