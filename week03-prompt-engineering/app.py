import sys
from pathlib import Path

import streamlit as st
from pydantic import ValidationError

# ex2 does "from ex1_weak_vs_strong import ...", so add exercises/ to the search path
sys.path.insert(0, str(Path(__file__).parent / "exercises"))

from exercises.ex2_json_output import analyze

st.title("Multilingual Inquiry Classifier")
message = st.text_area("Customer message", height=120)

if st.button("Classify") and message.strip():
    try:
        result = analyze(message)
    except ValidationError as e:
        st.error(f"Model returned invalid JSON: {e}")
    else:
        st.json(result.model_dump())
        st.write("**Suggested reply:**", result.suggested_reply)