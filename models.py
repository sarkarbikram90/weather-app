"""
Database Models
Defines the schema for storing weather queries
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from datetime import datetime
from database import Base

class WeatherQuery(Base):
    """
    Stores each weather API query for analytics
    
    Why we store this:
    - Track API usage patterns
    - Analyze cache effectiveness
    - Monitor popular cities
    - Generate usage statistics
    """
    __tablename__ = "weather_queries"
    
    id = Column(Integer, primary_key=True, index=True)
    city = Column(String, index=True)  # Index for fast lookups
    country_code = Column(String)
    temperature = Column(Float)
    description = Column(String)
    cached = Column(Boolean, default=False)  # Was this served from cache?
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<WeatherQuery(city={self.city}, temp={self.temperature}, cached={self.cached})>"
