import streamlit as st
import json
import requests

# Load datasets
with open('ahmedabad_neighbourhood_data.json', 'r', encoding='utf-8') as f:
    ahmedabad_data = json.load(f)

with open('pune_neighbourhood_data.json', 'r', encoding='utf-8') as f:
    pune_data = json.load(f)

cities = {
    "Ahmedabad": ahmedabad_data,
    "Pune": pune_data
}

st.title("AI Neighbourhood Intelligence Tool")

# Select city
city = st.selectbox("Select City", list(cities.keys()))

# Select location
locations = [loc['location'] for loc in cities[city]]
location = st.selectbox("Select Location", locations)

if st.button("Get Insights"):
    # Find location info
    location_info = next(loc for loc in cities[city] if loc['location'] == location)
    
    # Prepare prompt
    prompt = f"""
You are a real estate neighbourhood expert.
I will give you structured data about a location.
You must create a clear scorecard and summary.

Data:
Location: {location_info['location']}
Safety Score: {location_info['safety_score']} / 10
Traffic Score: {location_info['traffic_score']} / 10
Schools: {location_info['schools']}
Hospitals: {location_info['hospitals']}
Future Growth: {location_info['future_growth']}
Average Price per Sqft: ₹{location_info['avg_price_per_sqft']}

Instructions:
1. Create a table with:
   - Safety Rating (/10)
   - Traffic Rating (/10)
   - Education & Healthcare Rating (/10) (calculated from schools & hospitals)
   - Future Growth Potential
   - Avg Price/Sqft
2. Give a short paragraph (max 3 sentences) summarising the neighbourhood for a buyer.
3. Keep it professional, clear, and positive but realistic.
""".strip()

    # DeepSeek API call
    API_KEY = "sk-54bd3323c4d14bf08b941f0bff7a47d5"
    url = "https://api.deepseek.com/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": prompt}]
    }

    response = requests.post(url, headers=headers, json=payload)
    
    if response.status_code == 200:
        content = response.json()['choices'][0]['message']['content']
        st.markdown(content)
    else:
        st.error(f"API call failed: {response.status_code} - {response.text}")