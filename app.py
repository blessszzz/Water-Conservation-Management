import streamlit as st
import pandas as pd
import joblib
from pathlib import Path

# Set up the app.
st.set_page_config(page_title="Household Water Planner")
st.title("Household Water Planner")
st.write("Plan your stored water during an interruption.")

# Find files in the same folder as this app.
app_folder = Path(__file__).resolve().parent

try:
    # Load the trained model and historical consumption data.
    model = joblib.load(app_folder / "water_model.joblib")
    water_data = pd.read_csv(app_folder / "data.csv")

    # Select the latest recorded year.
    latest_record = water_data.sort_values("Year").tail(1)
    latest_year = int(latest_record["Year"].iloc[0])

    # Prepare an input with the same column name used in training.
    model_input = latest_record[
        ["Daily per capita domestic water consumption (l/day)"]
    ].copy()
    model_input.columns = ["Consumption"]

    # Predict the national average for the following year.
    ai_estimate = float(model.predict(model_input)[0])

except (FileNotFoundError, KeyError, ValueError) as error:
    st.error(
        "Could not load the model or data. Check that water_model.joblib "
        "and data.csv are in the same folder as app.py."
    )
    st.code(str(error))
    st.stop()

# Explain exactly what the AI predicts.
st.info(
    f"AI national reference for {latest_year + 1}: "
    f"{ai_estimate:.1f} litres per person per day."
)
st.caption(
    "An experimental prediction of the national annual average, "
    "not a prediction of your household's habits or a live forecast."
)

# Let the user decide which consumption estimate to use.
estimate_source = st.radio(
    "How would you like to estimate your water use?",
    [
        "Enter my own estimate",
        "Estimate from my household's activities",
        "Use AI national estimate",
    ],
)

with st.form("water_plan"):
    # Collect household information.
    tank_water = st.number_input(
        "Water currently in your tank (litres)",
        min_value=0.0,
        value=1000.0,
        step=50.0
    )

    people = st.number_input(
        "Number of people",
        min_value=1,
        value=4,
        step=1
    )

    if estimate_source == "Enter my own estimate":
        daily_use = st.number_input(
            "Daily water use per person (litres)",
            min_value=1.0,
            value=100.0,
            step=5.0,
        )

    elif estimate_source == "Estimate from my household's activities":
        st.write("Estimate the litres used by your **whole household** in one day.")

        showers = st.number_input("Showers and baths (L/day)", min_value=0.0)
        toilets = st.number_input("Toilet flushing (L/day)", min_value=0.0)
        laundry = st.number_input("Laundry (L/day)", min_value=0.0)
        other = st.number_input(
            "Cooking, dishes and other uses (L/day)", min_value=0.0
        )

        # The planner expects litres per person per day.
        # Divide by household size so it doesn't count everyone twice.
        daily_use = (showers + toilets + laundry + other) / people

    else:
        daily_use = ai_estimate
        st.write(f"Using AI reference: **{daily_use:.1f} litres/person/day**")

    # The user supplies the expected interruption duration.
    interruption_days = st.number_input(
        "Expected interruption duration (days)",
        min_value=0.1,
        value=3.0,
        step=0.5
    )

    calculate = st.form_submit_button("Calculate my water plan")

if calculate:
    # Calculate household demand and storage duration.
    daily_demand = people * daily_use
    days_remaining = tank_water / daily_demand
    water_needed = daily_demand * interruption_days
    shortage = max(0.0, water_needed - tank_water)

    st.subheader("Your water plan")
    st.write(f"Estimate selected: **{estimate_source}**")

    st.metric(
        "Estimated time until tank is empty",
        f"{days_remaining:.2f} days"
    )
    st.metric(
        "Estimated household demand",
        f"{daily_demand:.1f} litres/day"
    )

    if shortage > 0:
        st.warning(
            f"Stored water does not cover the estimated demand. "
            f"Additional water needed: {shortage:.1f} litres."
        )

        # Calculate the budget that spreads available water over the cut.
        daily_budget = tank_water / interruption_days

        st.write(
            f"To stretch the stored water across the interruption: "
            f"**{daily_budget:.1f} litres per household per day**, "
            f"or **{daily_budget / people:.1f} litres per person per day**."
        )
        st.caption(
            "This budget is a calculation, not a recommended minimum. "
            "Arrange additional safe water if essential needs cannot be met."
        )
    else:
        water_left = tank_water - water_needed
        st.success("Stored water covers the estimated demand.")
        st.write(f"Estimated water remaining: **{water_left:.1f} litres**.")

    st.caption(
        "Planning results use formulas. They assume constant daily use, "
        "no refilling, and no other water losses."
    )

# Explain the model separately from the household calculations.
with st.expander("About the AI"):
    st.write(
        "The linear regression model learned to estimate the following "
        "year's national consumption from the previous year's consumption."
    )
    st.write(
        "Notebook evaluation: model average error approximately "
        "3.05 litres/person/day; previous-year baseline error 5.0."
    )
    st.write(
        "Evaluation used only two test years, so the evidence is limited. "
        "The model does not predict household habits or when supply returns."
    )