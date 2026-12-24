"""Smart Agriculture Assistant - run with: streamlit run app.py"""
import streamlit as st

from database import get_records, init_db, save_record
from recommender import load_crops, recommend, soil_care_tips, validate_ph

SOILS = ["Loam", "Sandy loam", "Clay loam", "Clay", "Black", "Red"]
SEASONS = ["Kharif", "Rabi", "Zaid"]
WATER = ["Low", "Medium", "High"]
NPK = ["Not known", "Low", "Medium", "High"]

st.set_page_config(page_title="Smart Agriculture Assistant")
st.title("Smart Agriculture Assistant")
st.caption("Educational guidance only. It does not replace laboratory soil testing "
           "or advice from local agricultural experts.")
init_db()

with st.form("field_form"):
    farm = st.text_input("Field name (avoid personal details)")
    soil = st.selectbox("Soil type", SOILS)
    ph = st.number_input("Soil pH", value=None, step=0.1, format="%.1f")
    season = st.selectbox("Season", SEASONS)
    water = st.selectbox("Water availability", WATER, index=1)
    st.write("Optional: nutrient status from your soil test report")
    col1, col2, col3 = st.columns(3)
    n = col1.selectbox("Nitrogen (N)", NPK)
    p = col2.selectbox("Phosphorus (P)", NPK)
    k = col3.selectbox("Potassium (K)", NPK)
    submitted = st.form_submit_button("Recommend crops")

if submitted:
    valid, message = validate_ph(ph)
    if not valid:
        st.error(message)
        st.session_state.pop("result", None)
    else:
        st.session_state.result = {
            "farm_label": farm.strip(), "soil_type": soil, "ph": ph,
            "season": season, "water_level": water,
            "n_status": n, "p_status": p, "k_status": k,
        }

# The result is kept in session_state so that the Save button still works
result = st.session_state.get("result")
if result:
    _, warning = validate_ph(result["ph"])
    if warning:
        st.warning(warning)
    matches = recommend(load_crops(), result["soil_type"], result["ph"],
                        result["season"], result["water_level"])
    st.subheader("Recommended crops")
    if not matches:
        st.info("No crop in the current dataset matches well enough. Consult a local expert.")
    for item in matches:
        with st.expander(f"{item['crop']} - match score {item['score']}/100", expanded=True):
            for reason in item["reasons"]:
                st.write("- " + reason)
            st.write("Note: " + item["notes"])
    st.caption("The score shows how many rules match. It is not accuracy or expected yield.")

    st.subheader("Soil care")
    for tip in soil_care_tips(result["ph"], result["n_status"],
                              result["p_status"], result["k_status"]):
        st.write("- " + tip)

    if st.button("Save this record"):
        if not result["farm_label"]:
            st.error("Enter a field name, then press Recommend crops again.")
        else:
            names = ", ".join(item["crop"] for item in matches) or "None"
            save_record({**result, "recommended_crops": names})
            st.success("Record saved.")

st.subheader("Saved farm records")
records = get_records()
if records:
    st.dataframe(records, hide_index=True)
else:
    st.write("No records yet.")
