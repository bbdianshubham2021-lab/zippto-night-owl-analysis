
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Zippto Night Owl Dashboard",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 ZIPTTO NIGHT OWL")
st.subheader("Night Operations: Business Performance Dashboard")
st.caption("Since 28 September 2026 | Delivered orders | Night: 12 AM–4 AM IST")

city = pd.read_csv("city_net_gmv.csv")
results = pd.read_csv("assignment_results.csv")

st.header("Business Performance")

for start in range(0, len(results), 3):
    cols = st.columns(3)
    for col, (_, row) in zip(cols, results.iloc[start:start+3].iterrows()):
        with col:
            st.metric(str(row["Metric"]), str(row["Result"]))

st.divider()
st.header("City-wise GMV")

st.bar_chart(
    city.set_index("city")[["net_gmv"]]
)

st.subheader("Delivered GMV vs Refunded GMV")

st.bar_chart(
    city.set_index("city")[["delivered_gmv", "refunded_gmv"]]
)

st.subheader("City-wise Data")
st.dataframe(city, use_container_width=True)

st.caption("Source: Zippto Night Owl order analysis")

import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Zippto Night Owl Dashboard",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 ZIPTTO NIGHT OWL")
st.subheader("Night Operations: Business Performance Dashboard")
st.caption("Since 28 September 2026 | Delivered orders | Night: 12 AM–4 AM IST")

city = pd.read_csv("city_net_gmv.csv")
results = pd.read_csv("assignment_results.csv")

st.header("Business Performance")

for start in range(0, len(results), 3):
    cols = st.columns(3)
    for col, (_, row) in zip(cols, results.iloc[start:start+3].iterrows()):
        with col:
            st.metric(str(row["Metric"]), str(row["Result"]))

st.divider()
st.header("City-wise GMV")

st.bar_chart(
    city.set_index("city")[["net_gmv"]]
)

st.subheader("Delivered GMV vs Refunded GMV")

st.bar_chart(
    city.set_index("city")[["delivered_gmv", "refunded_gmv"]]
)

st.subheader("City-wise Data")
st.dataframe(city, use_container_width=True)

st.caption("Source: Zippto Night Owl order analysis")
