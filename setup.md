# Territory Control System Setup Guide

## Overview
You now have a complete territory conquest system where run clubs compete to control neighborhoods in Miami! 🏃‍♂️🗺️

## What's New

### Features
- **Interactive Territory Map**: Visual map showing which clubs control each neighborhood
- **Territory Conquest**: Clubs capture neighborhoods by running the most in that area
- **Contested Zones**: See when multiple clubs are battling for control
- **Real-time Stats**: Track runs, club rankings, and territory control
- **Activity Feed**: See recent captures, defenses, and challenges

### Database Schema
- **Clubs**: Run clubs with colors, member counts, territories
- **Neighborhoods**: Geographic areas with boundaries and coordinates
- **TerritoryControl**: Weekly tracking of who controls what

## Setup Steps

### 1. Update Backend Files

Create/Update these files in your `backend/` directory:

**New Files:**
- `db_init_territories.py` - Extended database initialization with territory tables
- `territories.py` - API endpoints for territory data

**Keep Existing:**
- `auth.py`
- `pull_activities.py`
- `leaderboard.py`

### 2. Update Frontend

Replace `src/pages/Dashboard.jsx` with the new map-based version that includes:
- Interactive SVG map of Miami
- Click on neighborhoods to see details
- Club rankings and stats
- Territory activity feed

### 3. Initialize Database

```bash
# Make sure LocalStack is running
docker-compose up -d

# Run the new initialization script
python backend/db_init_territories.py
```

This will:
- ✓ Create all necessary tables
- ✓ Seed 3 run clubs (Miami Runners, Ocean Striders, Sunshine Squad)
- ✓ Seed 10 Miami neighborhoods
- ✓ Set initial territory control data

### 4. Update SAM Template

Your `template.yaml` should now include the `TerritoryLambda` function with these endpoints:
- `GET /territories/{city_id}` - Get all territories
- `GET /territories/{city_id}/clubs` - Get all clubs
- `GET /territories/{city_id}/neighborhood/{neighborhood_id}` - Get neighborhood details

### 5. Deploy and Run

```bash
# Build Lambda functions
sam build

# Start API
sam local start-api --env-vars env.json

# In another terminal, start frontend
cd frontend
npm run dev
```

### 6. Test It Out!

1. Open `http://localhost:5173`
2. Connect with Strava
3. Navigate to Dashboard
4. See the interactive Miami territory map!

## API Endpoints

### Get All Territories
```bash
GET /territories/miami

Response:
{
  "city_id": "miami",
  "territories": [
    {
      "id": "wynwood",
      "name": "Wynwood",
      "x": 30,
      "y": 40,
      "controlledBy": "club_1",
      "contestedBy": ["club_2"],
      "runs": 145
    },
    ...
  ]
}
```

### Get All Clubs
```bash
GET /territories/miami/clubs

Response:
{
  "city_id": "miami",
  "clubs": [
    {
      "id": "club_1",
      "name": "Miami Runners",
      "color": "#f97316",
      "memberCount": 234,
      "totalRuns": 1038,
      "territoriesControlled": 6
    },
    ...
  ]
}
```

### Get Neighborhood Details
```bash
GET /territories/miami/neighborhood/wynwood

Response:
{
  "id": "wynwood",
  "name": "Wynwood",
  "x": 30,
  "y": 40,
  "bounds": {
    "min_lat": 25.7989,
    "max_lat": 25.8149,
    "min_lng": -80.2046,
    "max_lng": -80.1906
  },
  "controlledBy": "club_1",
  "contestedBy": ["club_2"],
  "runs": 145,
  "lastUpdated": "2025-01-XX..."
}
```

## How Territory Control Works

### Capture Rules
1. **Control**: Club with most runs in a neighborhood controls it
2. **Contest**: When another club has >30% of runs, they "contest" the territory
3. **Neutral**: If no club has >50% of runs, territory is neutral
4. **Weekly Reset**: Territory stats reset weekly (Monday)

### Integration with Strava

When activities sync from Strava (`pull_activities.py`):
1. Activity coordinates are checked against neighborhood boundaries
2. Run is attributed to user's club
3. Territory control stats are updated
4. If threshold is met, control switches

## Next Steps

### Phase 1 - Connect to Real Data ✅
- [x] Create territory database schema
- [x] Build API endpoints
- [x] Create interactive map UI
- [x] Seed initial data

### Phase 2 - Live Updates (TODO)
- [ ] Update `pull_activities.py` to track neighborhood runs
- [ ] Calculate territory control from real Strava data
- [ ] Add WebSocket for real-time updates
- [ ] Implement weekly reset logic

### Phase 3 - Enhanced Features (TODO)
- [ ] Add territory history/timeline
- [ ] Create conquest notifications
- [ ] Add club challenges/missions
- [ ] Implement territory bonuses
- [ ] Create leaderboard for most territories held

### Phase 4 - Gamification (TODO)
- [ ] Achievement system
- [ ] Streak tracking
- [ ] Territory defense bonuses
- [ ] Club rivalries
- [ ] Special events

## Customization

### Adding New Cities

1. Add city data to `Cities` table
2. Create neighborhoods with coordinates
3. Define neighborhood boundaries
4. Initialize clubs for that city

### Adding New Neighborhoods

```python
{
    "city_id": "miami",
    "neighborhood_id": "new_area",
    "name": "New Area",
    "x": Decimal("50"),  # SVG coordinate
    "y": Decimal("50"),  # SVG coordinate
    "bounds": json.dumps({
        "min_lat": 25.7xxx,
        "max_lat": 25.8xxx,
        "min_lng": -80.2xxx,
        "max_lng": -80.1xxx
    })
}
```

### Customizing Colors

Edit club colors in `db_init_territories.py`:
```python
"color": "#f97316"  # Tailwind orange-600
```

Color palette suggestions:
- Orange: `#f97316`
- Blue: `#3b82f6`
- Yellow: `#eab308`
- Green: `#22c55e`
- Purple: `#a855f7`
- Red: `#ef4444`

## Troubleshooting

### Map Not Showing
- Check browser console for errors
- Verify API is running: `curl http://localhost:3000/territories/miami`
- Check CORS headers in responses

### No Territory Data
- Run `python backend/db_init_territories.py`
- Check LocalStack is running: `docker ps`
- Verify tables exist: Check LocalStack logs

### Neighborhoods Not Clickable
- Check SVG viewBox dimensions (0 0 100 100)
- Verify x,y coordinates are within 0-100 range
- Check onClick handlers in code

## File Structure

```
turf/
├── backend/
│   ├── auth.py                    # OAuth
│   ├── pull_activities.py         # Strava sync
│   ├── leaderboard.py            # Leaderboards
│   ├── territories.py            # Territory API ✨ NEW
│   └── db_init_territories.py    # DB setup ✨ NEW
│
├── frontend/src/
│   └── pages/
│       ├── Home.jsx
│       ├── Callback.jsx
│       └── Dashboard.jsx         # Map interface ✨ UPDATED
│
├── template.yaml                 # ✨ UPDATED with TerritoryLambda
└── docker-compose.yml
```

## Support

Having issues? Check:
1. LocalStack logs: `docker-compose logs -f`
2. Lambda logs: `sam local logs`
3. Browser console
4. Network tab in DevTools

## What's Next?

The foundation is set! Now you can:
1. Connect real Strava activities to territories
2. Add more neighborhoods
3. Create more clubs
4. Implement weekly resets
5. Add push notifications for captures
6. Create club management features
7. Build mobile app

Happy conquering! 🏆