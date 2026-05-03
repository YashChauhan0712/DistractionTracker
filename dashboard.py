import json
import pandas as pd
import streamlit as st


SESSION_LOG_FILE = "session_log.json"



st.set_page_config(page_title="Distraction History", layout="wide")

st.title("Distraction Dashboard")
st.write("Your focus session history and distraction patterns.")

try:
    with open(SESSION_LOG_FILE, "r") as file:
        sessions = json.load(file)
except FileNotFoundError:
    sessions = []
except json.JSONDecodeError:
    sessions = []


if not sessions:
    st.warning("No session data found yet. Run a focus session first.")
    st.stop()


rows = []

for session in sessions:
    counts = session["distraction_counts"]


    rows.append({
        "Start Time": session["start_time"],
        "End Time": session["end_time"],
        "Duration Minutes": session["duration_minutes"],
        "Face Missing": counts.get("face-missing", 0),
        "Head Turned": counts.get("head_turned", 0),
        "Looking Down": counts.get("looking_down", 0),
        "Too Far": counts.get("too_far", 0),
        "Total Distractions": sum(counts.values())
    })

df = pd.DataFrame(rows)

st.subheader("Sessions Summary")

col1, col2, col3 = st.columns(3)

col1.metric("Total Sessions", len(df))
col2.metric("Total Focus TIme", f"{df['Duration Minutes'].sum():1f} min")
col3.metric("Total Distractions", int(df["Total Distractions"].sum()))

st.dataframe(df, use_container_width=True)

st.subheader("Distractions by Session")
st.bar_chart(df.set_index("Start Time")["Total Distractions"])

st.subheader("Distraction Type Totals")

type_totals = df[["Face Missing", "Head Turned", "Looking Down", "Too Far"]].sum()

st.bar_chart(type_totals)

st.subheader("Focus Duration by Session")
st.line_chart(df.set_index("Start Time")["Duration Minutes"])

best_session = df.loc[df["Total Distractions"].idxmin()]

st.subheader("Best Session")
st.write(best_session)

most_common = type_totals.idxmax()

st.subheader("Most Common Distraction")
st.write(most_common)

