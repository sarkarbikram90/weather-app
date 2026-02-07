# Weather Dashboard - Streamlit Edition

A beautiful, interactive weather dashboard demonstrating:
- 🌐 **REST API Integration** (OpenWeatherMap)
- ⚡ **Caching Strategy** (Session State)
- 💾 **Database Persistence** (SQLite)
- 📊 **Data Visualization** (Plotly)
- ☁️ **Cloud Deployment** (Streamlit Cloud)

![Dashboard Preview]

## Live Demo

**Deploy this to Streamlit Cloud in 2 minutes!**

## Quick Start - Run Locally (Windows)

### 1. Install Python 3.11+
Download from python.org

### 2. Setup Project

```bash
# Navigate to project folder
cd streamlit-weather

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Get OpenWeatherMap API Key

1. Sign up free at https://openweathermap.org/api
2. Get your API key
3. Create `.env` file:

```bash
# Copy example
copy .env.example .env

# Edit .env and add your key
WEATHER_API_KEY=your_actual_api_key_here
```

### 4. Run the App

```bash
streamlit run app.py
```

Opens automatically at http://localhost:8501

## Deploy to Streamlit Cloud (FREE)

### Why Streamlit Cloud?
- ✅ Free hosting
- ✅ Auto-deploys from GitHub
- ✅ HTTPS included
- ✅ No server management
- ✅ Perfect for demos and learning

### Deployment Steps (5 minutes)

#### 1. Push to GitHub

```bash
# Initialize git (if not done)
git init

# Create .gitignore
echo .env > .gitignore
echo venv/ >> .gitignore
echo __pycache__/ >> .gitignore
echo *.db >> .gitignore

# Commit
git add .
git commit -m "Weather dashboard"

# Push to GitHub
git remote add origin https://github.com/YOUR_USERNAME/weather-dashboard.git
git push -u origin main
```

#### 2. Deploy on Streamlit Cloud

1. Go to https://share.streamlit.io
2. Click "New app"
3. Select your GitHub repo: `weather-dashboard`
4. Main file path: `app.py`
5. Click "Advanced settings"
6. Add secrets:
   ```
   WEATHER_API_KEY = "your_api_key_here"
   ```
7. Click "Deploy"

**That's it!** Your app will be live at `https://your-app.streamlit.app`

#### Alternative: Use secrets.toml

Instead of GitHub, you can use Streamlit's secrets management:

1. In your deployed app, click "⋮" → "Settings" → "Secrets"
2. Add:
   ```toml
   WEATHER_API_KEY = "your_api_key_here"
   ```

## Using the Dashboard

### Testing Caching

1. **First search** for "London"
   - Shows: "🌐 Fresh Data - Fetched from API in 1.5s"
   - Data is now cached for 5 minutes

2. **Search "London" again** (within 5 min)
   - Shows: "⚡ Cached Result - Retrieved in 0.5ms (100x faster!)"
   - Notice the speed difference!

3. **Wait 5 minutes** and search again
   - Cache expires → Fetches fresh data

### Quick Select Buttons

Use the sidebar buttons for instant searches:
- 🇬🇧 London
- 🇺🇸 New York
- 🇫🇷 Paris
- 🇯🇵 Tokyo
- 🇮🇳 Mumbai
- 🇦🇺 Sydney

### Statistics Dashboard

- **Total Queries**: How many searches performed
- **Cache Hits**: How many served from cache
- **Cache Hit Rate**: Efficiency percentage
- **Recent Queries Table**: Last 20 searches
- **Temperature Chart**: Visual history

## How It Works - CS Concepts

### 1. Software Architecture

```
Streamlit UI (Frontend)
        ↓
Session State Cache (In-Memory)
        ↓
weather.py (API Client)
        ↓
HTTP Request
        ↓
OpenWeatherMap API
        ↓
JSON Response
        ↓
SQLite Database (Persistence)
```

### 2. Caching Strategy

**Why Cache?**
- External API calls are slow (1-2 seconds)
- API has rate limits (60 calls/minute free tier)
- Users often search same cities

**How We Cache:**
```python
# Session State = Python dictionary in RAM
st.session_state.cache = {
    "london:uk": {
        "temperature": 15.2,
        "description": "cloudy",
        # ... other data
    }
}

# With expiration timestamp
st.session_state.cache_times = {
    "london:uk": datetime(2024, 1, 15, 10, 30, 0)
}
```

**Cache Lifecycle:**
1. User searches → Check cache
2. If found & not expired → Return instantly
3. If not found → Fetch from API
4. Store in cache with timestamp
5. After 5 minutes → Expires

### 3. Database Persistence

**Session State vs Database:**

| Feature | Session State | SQLite Database |
|---------|--------------|-----------------|
| Speed | Microseconds | Milliseconds |
| Storage | RAM | Disk |
| Persistence | Lost on restart | Permanent |
| Best for | Temporary cache | Historical data |

**Why Both?**
- Cache = Fast, temporary (for user experience)
- Database = Permanent (for analytics, statistics)

### 4. API Communication

**HTTP Request Flow:**

```python
# Your code makes a request
requests.get("https://api.openweathermap.org/...")

# Behind the scenes:
1. DNS lookup (domain → IP address)
2. TCP connection (3-way handshake)
3. HTTPS encryption (TLS handshake)
4. HTTP request sent
5. Server processes
6. HTTP response received
7. Connection closed

# All this takes 1-2 seconds!
```

**API Response (JSON):**
```json
{
  "name": "London",
  "main": {
    "temp": 15.2,
    "humidity": 72
  },
  "weather": [{
    "description": "scattered clouds"
  }],
  "wind": {
    "speed": 3.5
  }
}
```

We transform this into our simplified format.

### 5. Concurrent Requests (FastAPI Comparison)

**Streamlit** (Single-threaded):
- Handles one request at a time
- Perfect for personal dashboards
- Simple to deploy

**FastAPI** (Async):
- Handles 1000s of requests simultaneously
- Perfect for production APIs
- Needs more infrastructure

**When to use each:**
- Dashboard for yourself/team → Streamlit
- Public API serving millions → FastAPI

## Project Structure

```
streamlit-weather/
├── app.py              # Main Streamlit application
├── weather.py          # OpenWeatherMap API client
├── database.py         # SQLite connection setup
├── models.py           # Database table schema
├── requirements.txt    # Python dependencies
├── .env.example        # Environment template
├── .streamlit/
│   └── config.toml     # Streamlit configuration
└── README.md           # This file
```

### File Responsibilities

**app.py** - User Interface
- Renders the dashboard
- Handles user input
- Manages caching logic
- Displays statistics

**weather.py** - External Communication
- Makes HTTP requests
- Handles API errors
- Transforms JSON responses

**database.py** - Persistence Layer
- Creates database connection
- Manages sessions

**models.py** - Data Schema
- Defines table structure
- Specifies column types
- Sets up indexes

## Key Features Demonstrated

### 1. Caching Performance
See real-time comparison:
- First request: ~1500ms
- Cached request: ~1ms
- **1500x faster!**

### 2. Visual Feedback
- Success/Info banners show cache status
- Temperature gauge with color zones
- Interactive charts with Plotly

### 3. Data Persistence
- All queries saved to database
- View history and trends
- Calculate cache efficiency

### 4. Error Handling
- Invalid city → Clear error message
- API timeout → Retry suggestion
- Missing API key → Setup instructions

## Customization Ideas

### Add More Features
```python
# Add forecast (5-day prediction)
# Add weather alerts
# Add air quality data
# Add location autocomplete
# Add favorite cities
# Add email notifications
```

### Change Theme
Edit `.streamlit/config.toml`:
```toml
[theme]
primaryColor="#YOUR_COLOR"
backgroundColor="#YOUR_COLOR"
```

### Add Authentication
```python
import streamlit_authenticator as stauth

# Require login
authenticator.login('Login', 'main')
```

## Troubleshooting

### "ModuleNotFoundError"
```bash
# Make sure virtual environment is active
venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

### "Invalid API Key"
1. Check .env file has your actual key
2. Verify key at https://openweathermap.org/api
3. Wait a few minutes after creating (activation delay)

### "City not found"
- Check spelling
- Use English city names
- Try adding country code (e.g., "Paris, FR")

### Database Issues
```bash
# Delete and recreate
del weather.db
# Restart app - will create new database
```

### Streamlit Cloud Deployment Fails
1. Check all files are committed to GitHub
2. Verify requirements.txt is in root
3. Make sure API key is in Secrets
4. Check app logs in Streamlit dashboard

## Performance Optimization

### Current Setup
- Cache: 5 minute TTL
- Database: SQLite (single file)
- Suitable for: Personal use, demos

### For Production Scale
- Cache: Redis (distributed)
- Database: PostgreSQL (with connection pooling)
- Add: Rate limiting, authentication
- Use: FastAPI instead of Streamlit

## Learning Path

### What You Now Understand

✅ **REST APIs**: HTTP requests, JSON, status codes
✅ **Caching**: TTL, cache invalidation, hit rates
✅ **Databases**: SQL, persistence, schemas
✅ **System Architecture**: Layers, separation of concerns
✅ **UI/UX**: Interactive dashboards, real-time feedback

### Next Steps

1. **Add More APIs**
   - News API, Stock prices, Social media
   
2. **Build FastAPI Version**
   - Handle concurrent users
   - Add authentication
   
3. **Learn Docker**
   - Container deployments
   - Multi-service apps
   
4. **Study Microservices**
   - Service mesh
   - API gateways

## Comparison: Streamlit vs FastAPI

| Feature | Streamlit | FastAPI |
|---------|-----------|---------|
| Use Case | Dashboards | APIs |
| Concurrency | Single user | Thousands |
| Deployment | Streamlit Cloud | AWS/Render/GCP |
| Complexity | Low | Medium |
| Learning Curve | Easy | Moderate |
| Best For | Demos, internal tools | Production backends |

**You have both versions in this project!**
- Streamlit: This folder
- FastAPI: `../weather-api` folder

## Resources

### Documentation
- Streamlit: https://docs.streamlit.io
- OpenWeatherMap: https://openweathermap.org/api
- SQLAlchemy: https://docs.sqlalchemy.org

### Tutorials
- Streamlit tutorials: https://streamlit.io/gallery
- REST API design: https://restfulapi.net
- Caching strategies: Web search "cache invalidation patterns"

### Community
- Streamlit forum: https://discuss.streamlit.io
- GitHub issues: Report bugs, request features

## Credits

Built to demonstrate:
- How software communicates with external services
- Why caching matters for performance
- How to structure data applications
- Real-world system design patterns

Perfect for learning CS fundamentals through hands-on building!

---

**Questions?** Open an issue or modify the code and experiment!

**Want to contribute?** Fork the repo and add features!

Happy learning! 🚀
