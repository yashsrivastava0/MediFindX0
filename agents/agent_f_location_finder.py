import folium
from geopy.geocoders import Nominatim
import random

def find_nearest_pharmacies(city=None, area=None):
    """
    Agent F: Finds and maps nearest pharmacies based on city and area input.
    """
    try:
        # If no city provided, use default location
        if not city or not city.strip():
            city = "New Delhi"
            area = "Connaught Place"
        
        # Geocode the location
        geolocator = Nominatim(user_agent="medifindx")
        location_query = f"{area}, {city}" if area else city
        location = geolocator.geocode(location_query)
        
        if location:
            user_location = (location.latitude, location.longitude)
        else:
            # Fallback to default location
            user_location = (28.6139, 77.2090)
            location_query = "New Delhi, India"
        
        # Mock pharmacy data around the location
        pharmacies = []
        for i in range(3):
            lat_offset = random.uniform(-0.01, 0.01)
            lon_offset = random.uniform(-0.01, 0.01)
            pharmacies.append({
                "name": f"Pharmacy {chr(65+i)}",
                "lat": user_location[0] + lat_offset,
                "lon": user_location[1] + lon_offset,
                "address": f"Near {location_query}"
            })
        
        # Create the map
        m = folium.Map(location=user_location, zoom_start=15)
        
        # Add user location marker
        folium.Marker(
            user_location, 
            tooltip="You are here", 
            icon=folium.Icon(color='red', icon='info-sign')
        ).add_to(m)
        
        # Add pharmacy markers
        for i, p in enumerate(pharmacies):
            folium.Marker(
                [p["lat"], p["lon"]], 
                tooltip=p["name"],
                popup=f"{p['name']}<br>{p['address']}",
                icon=folium.Icon(color='green', icon='info-sign')
            ).add_to(m)
        
        return m._repr_html_()
    
    except Exception as e:
        # Return a simple HTML message if mapping fails
        return f"""
        <div style="padding: 20px; background: #f0f0f0; border-radius: 10px;">
            <h3>Pharmacy Finder</h3>
            <p><strong>Location:</strong> {city or 'New Delhi'}, {area or 'India'}</p>
            <p><strong>Status:</strong> Map generation failed. Please try again.</p>
            <p><strong>Error:</strong> {str(e)}</p>
            <p><em>Note: This is a demo. In a real app, this would show actual pharmacy locations.</em></p>
        </div>
        """