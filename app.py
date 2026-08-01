import streamlit as st
import requests
import json
import os
from io import BytesIO
from dotenv import load_dotenv
from groq import Groq
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

def create_pdf(content):
    buffer = BytesIO()

    doc = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()

    story = []

    for line in content.split("\n"):
        story.append(Paragraph(line, styles["Normal"]))

    doc.build(story)

    buffer.seek(0)

    return buffer

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

client = Groq(api_key=GROQ_API_KEY)

HISTORY_FILE = "history.json"

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    return []

def save_history(trip):
    history = load_history()
    history.append(trip)

    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)

st.sidebar.title("🌍 AI Smart Travel Planner")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Home",
        "✈️ Travel Planner",
        "📜 History"
    ]
)

if page == "🏠 Home":

    st.markdown(
        "<h1 style='text-align:center;color:#1E88E5;'>🌍 AI Smart Travel Planner</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<h4 style='text-align:center;'>Plan your dream vacation using Artificial Intelligence</h4>",
        unsafe_allow_html=True
    )

    st.image(
        "https://images.unsplash.com/photo-1507525428034-b723cf961d3e",
        use_container_width=True
    )

    st.markdown("## ✨ Features")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.success("📅 AI Itinerary")
        st.write("Generate day-wise travel plans.")

    with c2:
        st.success("🏨 Hotels & Restaurants")
        st.write("Best recommendations.")

    with c3:
        st.success("☀ Weather & Budget")
        st.write("Weather forecast and budget estimation.")

    st.divider()

    st.markdown("### Why Choose This App?")

    st.write("""
    ✔ AI Generated Travel Plans

    ✔ Hotel Recommendations

    ✔ Restaurant Suggestions

    ✔ Budget Estimation

    ✔ Weather Forecast

    ✔ Google Maps

    ✔ Download PDF

    ✔ Travel History
    """)

elif page == "📜 History":

    st.title("📜 Travel History")

    history = load_history()

    if len(history) == 0:

        st.info("No travel plans available.")

    else:

        for trip in reversed(history):

            with st.expander(f"🌍 {trip['Destination']}"):

                st.write("📍 Starting City:", trip["Starting City"])
                st.write("📅 Date:", trip["Date"])
                st.write("🗓 Days:", trip["Days"])
                st.write("💰 Budget:", trip["Budget"])

                st.markdown("---")

                st.markdown(trip["Travel Plan"])

else:

    st.title("✈️ AI Smart Travel Planner")
    st.write("Fill in your travel details below.")

    col1, col2 = st.columns(2)

    with col1:

        destination = st.text_input("🌍 Destination")

        source = st.text_input("📍 Starting City")

        start_date = st.date_input("📅 Start Date")

        days = st.slider(
            "🗓 Number of Days",
            1,
            15,
            5
        )

    with col2:

        travelers = st.number_input(
            "👨‍👩‍👧 Number of Travelers",
            1,
            10,
            2
        )

        budget = st.selectbox(
            "💰 Budget",
            [
                "Low",
                "Medium",
                "High"
            ]
        )

        hotel_type = st.selectbox(
            "🏨 Hotel Type",
            [
                "Budget Hotel",
                "3 Star",
                "4 Star",
                "5 Star",
                "Luxury Resort"
            ]
        )

    interests = st.multiselect(
        "❤️ Interests",
        [
            "Adventure",
            "Nature",
            "Shopping",
            "Photography",
            "Historical Places",
            "Food",
            "Nightlife",
            "Museums",
            "Beaches",
            "Hiking"
        ]
    )

    food = st.selectbox(
        "🍜 Food Preference",
        [
            "Vegetarian",
            "Non Vegetarian",
            "Vegan",
            "No Preference"
        ]
    )

    transport = st.selectbox(
        "🚆 Preferred Transport",
        [
            "Metro",
            "Bus",
            "Taxi",
            "Rental Car",
            "Walking"
        ]
    )

    trip_details = f"""
Destination: {destination}
Starting City: {source}
Travel Date: {start_date}
Duration: {days} days
Travelers: {travelers}
Budget: {budget}
Hotel Type: {hotel_type}
Food Preference: {food}
Preferred Transport: {transport}
Interests: {', '.join(interests)}
"""

    st.divider()

    generate = st.button(
        "🚀 Generate AI Travel Plan",
        use_container_width=True
    )

    if generate:

        if destination.strip() == "":
            st.error("Please enter a destination.")
            st.stop()

        if source.strip() == "":
            st.error("Please enter your starting city.")
            st.stop()

        with st.spinner("🤖 Generating your AI Travel Plan..."):

            prompt = f"""
    You are an expert AI Travel Planner.

    Create a detailed travel plan.

    Destination: {destination}
    Starting City: {source}
    Travel Date: {start_date}
    Duration: {days} days
    Travelers: {travelers}
    Budget: {budget}
    Hotel Type: {hotel_type}
    Food Preference: {food}
    Preferred Transport: {transport}
    Interests: {', '.join(interests)}

    Return the answer in Markdown.

    # 🌍 Trip Summary

    # 📅 Day-wise Itinerary

    # 🏨 Best Hotels

    # 🍽 Best Restaurants

    # 🚆 Transportation

    # 💰 Estimated Budget

    # 🎒 Packing Tips

    # ⚠ Safety Tips
    """

            try:

                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )

                travel_plan = response.choices[0].message.content

                save_history(
                    {
                        "Destination": destination,
                        "Starting City": source,
                        "Date": str(start_date),
                        "Days": days,
                        "Budget": budget,
                        "Travel Plan": travel_plan
                    }
                )

                st.success("✅ Travel Plan Generated Successfully!")

                # ===========================
                # Current Weather
                # ===========================

                weather = None

                if WEATHER_API_KEY:

                    try:

                        url = f"https://api.openweathermap.org/data/2.5/weather?q={destination}&appid={WEATHER_API_KEY}&units=metric"

                        weather = requests.get(url).json()
                        st.write(weather)

                    except:
                        weather = None

                # ===========================
                # Dashboard Tabs
                # ===========================

                tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
                    "📅 Itinerary",
                    "🏨 Hotels",
                    "🍽 Restaurants",
                    "💰 Budget",
                    "🚆 Transport",
                    "🌦 Tips",
                    "☀ Weather"
                ])

                # ===========================
                # Itinerary
                # ===========================

                with tab1:

                    st.subheader("📅 Complete Travel Plan")

                    st.markdown(travel_plan)

                    pdf = create_pdf(travel_plan)

                    st.download_button(
                        "📄 Download Travel Plan as PDF",
                        pdf,
                        file_name=f"{destination}_Travel_Plan.pdf",
                        mime="application/pdf"
                    )

                    st.divider()

                    st.subheader("📍 Google Maps")

                    st.markdown(
                        f"[📍 Open {destination} in Google Maps](https://www.google.com/maps/search/{destination.replace(' ', '+')})"
                    )

                # ===========================
                # Hotels
                # ===========================

                with tab2:

                    st.subheader("🏨 Best Hotels")

                    hotel_prompt = f"""
                Suggest the 5 best hotels in {destination}.

                Budget: {budget}
                Hotel Type: {hotel_type}

                For each hotel include:

                - Hotel Name
                - Address
                - Rating
                - Price per Night
                - Why it is recommended
                """

                    hotel_response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {"role": "user", "content": hotel_prompt}
                        ]
                    )

                    st.markdown(hotel_response.choices[0].message.content)

                # ===========================
                # Restaurants
                # ===========================

                with tab3:

                    st.subheader("🍽 Best Restaurants")

                    restaurant_prompt = f"""
                Suggest the 5 best restaurants in {destination}.

                Include:

                - Restaurant Name
                - Address
                - Famous Dish
                - Approximate Cost
                - Rating
                """

                    restaurant_response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {"role": "user", "content": restaurant_prompt}
                        ]
                    )

                    st.markdown(restaurant_response.choices[0].message.content)

                # ===========================
                # Budget
                # ===========================

                with tab4:

                    st.subheader("💰 Estimated Budget")

                    budget_prompt = f"""
                Estimate the travel budget.

                Destination: {destination}
                Days: {days}
                Travelers: {travelers}
                Budget Level: {budget}

                Include:

                - Flight Cost
                - Hotel Cost
                - Food Cost
                - Local Transport
                - Sightseeing
                - Shopping
                - Total Cost

                Return the answer as a table.
                """

                    budget_response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {"role": "user", "content": budget_prompt}
                        ]
                    )

                    st.markdown(budget_response.choices[0].message.content)

                # ===========================
                # Transport
                # ===========================

                with tab5:

                    st.subheader("🚆 Transportation")

                    transport_prompt = f"""
                Explain transportation in {destination}.

                Include:

                - Metro
                - Bus
                - Taxi
                - Rental Car
                - Walking
                - Approximate Costs
                - Best Travel Pass
                """

                    transport_response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {"role": "user", "content": transport_prompt}
                        ]
                    )

                    st.markdown(transport_response.choices[0].message.content)

                # ===========================
                # Tips
                # ===========================

                with tab6:

                    st.subheader("🌦 Travel Tips")

                    tips_prompt = f"""
                Give travel tips for {destination}.

                Include:

                - Packing Tips
                - Safety Tips
                - Weather Advice
                - Currency
                - Local Customs
                - Emergency Numbers
                - Tourist Scams
                """

                    tips_response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {"role": "user", "content": tips_prompt}
                        ]
                    )

                    st.markdown(tips_response.choices[0].message.content)

                # ===========================
                # Weather
                # ===========================

                with tab7:

                    st.subheader("☀ Current Weather")

                if weather and weather.get("cod") == 200:

                        col1, col2, col3 = st.columns(3)

                        with col1:
                            st.metric("🌡 Temperature", f"{weather['main']['temp']} °C")

                        with col2:
                            st.metric("💧 Humidity", f"{weather['main']['humidity']} %")

                        with col3:
                            st.metric("💨 Wind Speed", f"{weather['wind']['speed']} m/s")

                        st.success(weather["weather"][0]["description"].title())

                else:

                        st.warning("Weather information not available.")

            except Exception as e:

                st.error("Error while generating travel plan.")
                st.exception(e)
                st.stop()