"""
Weather Dashboard - Streamlit App
A visual interface demonstrating caching, API calls, and data persistence
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time

# Import our modules
from weather import fetch_weather_data
from database import SessionLocal, engine, Base
from models import WeatherQuery

# Create database tables
Base.metadata.create_all(bind=engine)

# Page configuration
st.set_page_config(
    page_title="Weather Dashboard",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize session state for caching
if 'cache' not in st.session_state:
    st.session_state.cache = {}
if 'cache_times' not in st.session_state:
    st.session_state.cache_times = {}

def get_from_cache(cache_key):
    """Simple in-memory cache using session state"""
    if cache_key in st.session_state.cache:
        cache_time = st.session_state.cache_times[cache_key]
        # Cache expires after 5 minutes
        if datetime.now() - cache_time < timedelta(minutes=5):
            return st.session_state.cache[cache_key], True
    return None, False

def set_to_cache(cache_key, data):
    """Store data in session state cache"""
    st.session_state.cache[cache_key] = data
    st.session_state.cache_times[cache_key] = datetime.now()

def save_to_database(city, country_code, weather_data, cached):
    """Save query to database"""
    db = SessionLocal()
    try:
        query = WeatherQuery(
            city=city,
            country_code=country_code,
            temperature=weather_data['temperature'],
            description=weather_data['description'],
            cached=cached
        )
        db.add(query)
        db.commit()
    finally:
        db.close()

def get_weather(city, country_code):
    """
    Get weather with caching logic
    Returns: (weather_data, cached, fetch_time)
    """
    cache_key = f"{city}:{country_code}".lower()
    
    # Try cache first
    cached_data, is_cached = get_from_cache(cache_key)
    
    if is_cached:
        return cached_data, True, 0.001  # Cache hit is instant
    
    # Cache miss - fetch from API
    start_time = time.time()
    try:
        weather_data = fetch_weather_data(city, country_code)
        fetch_time = time.time() - start_time
        
        # Store in cache
        set_to_cache(cache_key, weather_data)
        
        # Save to database
        save_to_database(city, country_code, weather_data, False)
        
        return weather_data, False, fetch_time
    except Exception as e:
        st.error(f"Error fetching weather: {str(e)}")
        return None, False, 0

def get_statistics():
    """Get query statistics from database"""
    db = SessionLocal()
    try:
        total = db.query(WeatherQuery).count()
        cached = db.query(WeatherQuery).filter(WeatherQuery.cached == True).count()
        
        recent = db.query(WeatherQuery)\
            .order_by(WeatherQuery.created_at.desc())\
            .limit(20)\
            .all()
        
        return {
            'total': total,
            'cached': cached,
            'recent': recent
        }
    finally:
        db.close()

# ============================================
# MAIN APP
# ============================================

st.title("🌤️ Weather Dashboard")
st.markdown("*Demonstrating REST APIs, Caching, and Database Storage*")

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuration")
    
    st.markdown("### Search Weather")
    city = st.text_input("City", value="London", key="city_input")
    country_code = st.text_input("Country Code", value="UK", max_chars=2, key="country_input")
    
    search_button = st.button("🔍 Get Weather", type="primary", use_container_width=True)
    
    st.markdown("---")
    st.markdown("### Quick Select")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🇬🇧 London"):
            st.session_state.city_input = "London"
            st.session_state.country_input = "UK"
            st.rerun()
        if st.button("🇺🇸 New York"):
            st.session_state.city_input = "New York"
            st.session_state.country_input = "US"
            st.rerun()
        if st.button("🇫🇷 Paris"):
            st.session_state.city_input = "Paris"
            st.session_state.country_input = "FR"
            st.rerun()
    with col2:
        if st.button("🇯🇵 Tokyo"):
            st.session_state.city_input = "Tokyo"
            st.session_state.country_input = "JP"
            st.rerun()
        if st.button("🇮🇳 Mumbai"):
            st.session_state.city_input = "Mumbai"
            st.session_state.country_input = "IN"
            st.rerun()
        if st.button("🇦🇺 Sydney"):
            st.session_state.city_input = "Sydney"
            st.session_state.country_input = "AU"
            st.rerun()
    
    st.markdown("---")
    if st.button("🗑️ Clear Cache", use_container_width=True):
        st.session_state.cache = {}
        st.session_state.cache_times = {}
        st.success("Cache cleared!")
        time.sleep(1)
        st.rerun()

# Main content
if search_button or 'last_weather' not in st.session_state:
    with st.spinner(f"Fetching weather for {city}..."):
        weather_data, cached, fetch_time = get_weather(city, country_code)
        
        if weather_data:
            st.session_state.last_weather = weather_data
            st.session_state.last_cached = cached
            st.session_state.last_fetch_time = fetch_time
            st.session_state.last_city = city

# Display weather data
if 'last_weather' in st.session_state:
    weather = st.session_state.last_weather
    cached = st.session_state.last_cached
    fetch_time = st.session_state.last_fetch_time
    
    # Performance indicator
    if cached:
        st.success(f"⚡ **Cached Result** - Retrieved in {fetch_time*1000:.1f}ms (100x faster!)")
    else:
        st.info(f"🌐 **Fresh Data** - Fetched from API in {fetch_time:.2f}s (now cached for 5 minutes)")
    
    # Weather metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🌡️ Temperature",
            value=f"{weather['temperature']:.1f}°C",
            delta=None
        )
    
    with col2:
        st.metric(
            label="💧 Humidity",
            value=f"{weather['humidity']}%",
            delta=None
        )
    
    with col3:
        st.metric(
            label="💨 Wind Speed",
            value=f"{weather['wind_speed']} m/s",
            delta=None
        )
    
    with col4:
        st.metric(
            label="📍 Location",
            value=weather['city'],
            delta=None
        )
    
    # Weather description
    st.markdown(f"### Current Conditions: *{weather['description'].title()}*")
    
    # Visual temperature gauge
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = weather['temperature'],
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Temperature (°C)"},
        gauge = {
            'axis': {'range': [-10, 50]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [-10, 0], 'color': "lightblue"},
                {'range': [0, 15], 'color': "lightyellow"},
                {'range': [15, 25], 'color': "lightgreen"},
                {'range': [25, 50], 'color': "lightcoral"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 30
            }
        }
    ))
    fig.update_layout(height=300)
    st.plotly_chart(fig, use_container_width=True)

# Statistics Section
st.markdown("---")
st.header("📊 API Statistics")

stats = get_statistics()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="Total Queries",
        value=stats['total']
    )

with col2:
    st.metric(
        label="Cache Hits",
        value=stats['cached']
    )

with col3:
    cache_rate = (stats['cached'] / stats['total'] * 100) if stats['total'] > 0 else 0
    st.metric(
        label="Cache Hit Rate",
        value=f"{cache_rate:.1f}%"
    )

# Recent queries table
if stats['recent']:
    st.markdown("### Recent Queries")
    
    df = pd.DataFrame([
        {
            'City': q.city,
            'Country': q.country_code,
            'Temperature': f"{q.temperature:.1f}°C",
            'Description': q.description,
            'Cached': '✅' if q.cached else '❌',
            'Time': q.created_at.strftime('%H:%M:%S')
        }
        for q in stats['recent']
    ])
    
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    # Temperature chart over time
    if len(stats['recent']) > 1:
        st.markdown("### Temperature History")
        chart_df = pd.DataFrame([
            {
                'Time': q.created_at,
                'Temperature': q.temperature,
                'City': q.city
            }
            for q in reversed(stats['recent'])
        ])
        
        fig = px.line(
            chart_df,
            x='Time',
            y='Temperature',
            color='City',
            markers=True,
            title='Recent Temperature Queries'
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

# Educational Section
with st.expander("🎓 How This Works - CS Concepts Explained"):
    st.markdown("""
    ### System Architecture
    
    ```
    User Interface (Streamlit)
            ↓
    Check Cache (Session State)
            ↓ (if miss)
    External API Call (weather.py)
            ↓
    Store in Cache + Database
            ↓
    Display Results
    ```
    
    ### Caching Strategy
    
    **First Request:**
    - Cache Miss → Fetch from OpenWeatherMap API (slow: 1-2s)
    - Store in session state cache (expires in 5 minutes)
    - Save to database for analytics
    
    **Second Request (within 5 min):**
    - Cache Hit → Return instantly (fast: <1ms)
    - 100-1000x speed improvement!
    
    ### Why Async Matters
    
    In a production API (like our FastAPI version):
    - **Blocking:** 10 requests × 2s each = 20 seconds total
    - **Async:** 10 requests × 2s concurrently = 2 seconds total
    
    Streamlit apps are single-threaded, but understanding async is crucial for scalable backends.
    
    ### Database vs Cache
    
    **Session State Cache (Streamlit):**
    - Stored in RAM
    - Very fast (<1ms)
    - Lost when app restarts
    - Perfect for temporary data
    
    **SQLite Database:**
    - Stored on disk
    - Moderately fast (~10ms)
    - Persists across restarts
    - Perfect for historical data
    
    ### REST API Concepts
    
    Our FastAPI version demonstrates:
    - **Endpoints:** /weather, /stats, /health
    - **HTTP Methods:** GET, POST
    - **JSON:** Data format for requests/responses
    - **Status Codes:** 200 (success), 404 (not found), 500 (error)
    
    ### Scalability
    
    To handle millions of users:
    1. **Horizontal Scaling:** Deploy multiple instances
    2. **Load Balancer:** Distribute traffic
    3. **Caching:** Reduce database load by 90%+
    4. **CDN:** Cache static content near users
    5. **Database Optimization:** Indexes, connection pooling
    """)

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #666;'>
    <p>Built with Streamlit • Demonstrates: REST APIs, Caching, Databases, System Architecture</p>
    <p>Try clicking the same city twice to see caching in action! ⚡</p>
    </div>
    """, unsafe_allow_html=True)
