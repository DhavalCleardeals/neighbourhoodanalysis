import streamlit as st
import json
import requests
import pandas as pd

# Load datasets
with open('ahmedabad_neighbourhood_data.json', 'r', encoding='utf-8') as f:
    ahmedabad_data = json.load(f)

with open('pune_neighbourhood_data.json', 'r', encoding='utf-8') as f:
    pune_data = json.load(f)

cities = {
    "Ahmedabad": ahmedabad_data,
    "Pune": pune_data
}

all_data = ahmedabad_data + pune_data  # For chatbot context

API_KEY = "sk-54bd3323c4d14bf08b941f0bff7a47d5"
url = "https://api.deepseek.com/chat/completions"
headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def get_insights(location_info):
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

    payload = {
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": prompt}]
    }

    response = requests.post(url, headers=headers, json=payload)
    
    if response.status_code == 200:
        return response.json()['choices'][0]['message']['content']
    else:
        return f"API call failed: {response.status_code} - {response.text}"

def compute_edu_health(schools, hospitals):
    # Normalize to /10: assume max schools=14, hospitals=6
    norm_schools = (schools / 14) * 5
    norm_hospitals = (hospitals / 6) * 5
    return norm_schools + norm_hospitals

def map_future_growth(future_growth):
    mapping = {"High": 9, "Medium": 6, "Low": 3}
    return mapping.get(future_growth, 5)

# Main app with tabs
tab1, tab2, tab3 = st.tabs(["Single Location Insights", "Compare Two Locations", "Chat with Dhaval"])

with tab1:
    st.header("Single Location Insights")
    city = st.selectbox("Select City", list(cities.keys()), key="single_city")
    locations = [loc['location'] for loc in cities[city]]
    location = st.selectbox("Select Location", locations, key="single_loc")
    
    if st.button("Get Insights", key="single_btn"):
        location_info = next(loc for loc in cities[city] if loc['location'] == location)
        insights = get_insights(location_info)
        st.markdown(insights)
        
        # Bar chart for scores
        chart_data = {
            "Metric": ["Safety", "Traffic", "Education & Healthcare", "Future Growth"],
            "Score": [
                location_info['safety_score'],
                location_info['traffic_score'],
                compute_edu_health(location_info['schools'], location_info['hospitals']),
                map_future_growth(location_info['future_growth'])
            ]
        }
        df = pd.DataFrame(chart_data)
        st.bar_chart(df.set_index("Metric"))

with tab2:
    st.header("Compare Two Locations")
    col1, col2 = st.columns(2)
    
    with col1:
        city1 = st.selectbox("Select City 1", list(cities.keys()), key="comp_city1")
        locations1 = [loc['location'] for loc in cities[city1]]
        location1 = st.selectbox("Select Location 1", locations1, key="comp_loc1")
    
    with col2:
        city2 = st.selectbox("Select City 2", list(cities.keys()), key="comp_city2")
        locations2 = [loc['location'] for loc in cities[city2]]
        location2 = st.selectbox("Select Location 2", locations2, key="comp_loc2")
    
    if st.button("Compare", key="comp_btn"):
        loc1_info = next(loc for loc in cities[city1] if loc['location'] == location1)
        loc2_info = next(loc for loc in cities[city2] if loc['location'] == location2)
        
        insights1 = get_insights(loc1_info)
        insights2 = get_insights(loc2_info)
        
        col3, col4 = st.columns(2)
        with col3:
            st.subheader(location1)
            st.markdown(insights1)
        
        with col4:
            st.subheader(location2)
            st.markdown(insights2)
        
        # Grouped bar chart for comparison
        chart_data = {
            "Metric": ["Safety", "Traffic", "Education & Healthcare", "Future Growth"] * 2,
            "Score": [
                loc1_info['safety_score'], loc1_info['traffic_score'],
                compute_edu_health(loc1_info['schools'], loc1_info['hospitals']),
                map_future_growth(loc1_info['future_growth']),
                loc2_info['safety_score'], loc2_info['traffic_score'],
                compute_edu_health(loc2_info['schools'], loc2_info['hospitals']),
                map_future_growth(loc2_info['future_growth'])
            ],
            "Location": [location1] * 4 + [location2] * 4
        }
        df = pd.DataFrame(chart_data)
        st.bar_chart(df, x="Metric", y="Score", color="Location")

with tab3:
    st.header("Chat with Dhaval")
    st.write("Ask Dhaval any questions related to neighborhoods in Ahmedabad or Pune.")
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # User input
    if user_prompt := st.chat_input("Your question:"):
        st.session_state.messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)
        
        # Prepare prompt with data context
        data_str = json.dumps(all_data, indent=2)
        ai_prompt = f"""
You are Dhaval, a real estate neighbourhood expert for Ahmedabad and Pune.
Use the following data to answer queries accurately:

{data_str}

User query: {user_prompt}

Provide a helpful, professional response based on the data. If the query is not related to these areas, politely say so.
Keep responses concise and informative.
""".strip()
        
        payload = {
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": ai_prompt}]
        }
        
        response = requests.post(url, headers=headers, json=payload)
        
        if response.status_code == 200:
            ai_response = response.json()['choices'][0]['message']['content']
        else:
            ai_response = "Sorry, I encountered an error. Please try again."
        
        st.session_state.messages.append({"role": "assistant", "content": ai_response})
        with st.chat_message("assistant"):
            st.markdown(ai_response)
