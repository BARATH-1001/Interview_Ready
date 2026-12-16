"""InterviewReady: placement preparation app for Indian freshers.

    streamlit run app/app.py
"""

import streamlit as st

st.set_page_config(page_title="InterviewReady · Placement prep", page_icon="🎯", layout="wide")

from ui import sidebar, theme  # noqa: E402

theme()
pages = [
    st.Page("views/home.py", title="Start here", icon="🏠", default=True),
    st.Page("views/mock.py", title="Full mock test", icon="🚀"),
    st.Page("views/practice.py", title="Practice rounds", icon="🎯"),
    st.Page("views/report.py", title="My report", icon="📄"),
    st.Page("views/about.py", title="How accurate is it?", icon="🔬"),
]
nav = st.navigation(pages)
sidebar()
nav.run()
