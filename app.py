import os
import random
import re
from pathlib import Path

import pandas as pd
import streamlit as st


# FILE PATH
BASE = Path(__file__).resolve().parent
CSV = BASE / "data" / "students.csv"

COLS = ["admission_no", "status", "failed_subjects"]

MSG = {
    "PASS": [
        "YOU SURVIVED THE SEMESTER 🗿",
        "Academic weapon detected 🔥",
        "No backlogs. Main character energy."
    ],
    "FAIL": [
        "BRO GOT COOKED 💀",
        "Backlog DLC unlocked.",
        "Your villain origin story begins here.",
        "Supplementary arc incoming."
    ],
}


# PAGE SETTINGS
st.set_page_config(
    page_title="EEE 3-1 RESULTS 2026",
    page_icon="🎮",
    layout="centered"
)


# CSS DESIGN
st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Bungee&family=Space+Grotesk:wght@400;700&display=swap');

.stApp {
    background: radial-gradient(circle at 50% -10%, #2b1b5e, #0d0a1f 60%);
    color: #f2efff;
}

.stApp p, .stApp label {
    font-family: 'Space Grotesk', sans-serif;
}

h1.title {
    font-family: Bungee, Impact, sans-serif;
    text-align: center;
    font-size: clamp(1.8rem, 8vw, 3.2rem);
    color: #ffd23f;
    text-shadow: 4px 4px 0 #ff3d81;
}

.card {
    border: 3px solid var(--c);
    border-radius: 6px;
    box-shadow: 8px 8px 0 var(--c);
    background: #17112f;
    padding: 1.2rem;
    margin: 1rem 0;
    animation: pop .35s ease-out;
}

.card .big {
    font-family: Bungee, Impact, sans-serif;
    font-size: 3rem;
    color: var(--c);
}

.card li {
    font-size: 1.1rem;
}

@keyframes pop {
    from {
        transform: scale(.9);
        opacity: 0;
    }
}

@media (prefers-reduced-motion: reduce) {
    .card {
        animation: none;
    }
}

</style>

<h1 class="title">EEE 3-1 RESULTS 2026</h1>
""", unsafe_allow_html=True)


# VALIDATION FUNCTION
def validate(df):

    if list(df.columns) != COLS:
        return "Columns must be: " + ", ".join(COLS)

    if df.admission_no.duplicated().any():
        return "Duplicate admission numbers found."

    if not df.admission_no.str.fullmatch(r"\d{5}A\d{4}").all():
        return "Invalid admission number found."

    if not df.status.isin(["PASS", "FAIL", "UNKNOWN"]).all():
        return "Status must be PASS, FAIL or UNKNOWN."

    if ((df.status == "FAIL") !=
            (df.failed_subjects.str.strip() != "")).any():
        return "Only FAIL rows, and every FAIL row, must list failed subjects."

    return None


# LOAD CSV FILE
try:

    if not CSV.is_file():
        raise FileNotFoundError(
            f"CSV file not found: {CSV}. "
            f"Files in data folder: "
            f"{list((BASE / 'data').glob('*')) if (BASE / 'data').exists() else 'data folder missing'}"
        )

    df = pd.read_csv(CSV, dtype=str).fillna("")

    problem = validate(df)

except Exception as e:

    problem = str(e)


if problem:
    st.error(f"Result data could not be loaded. {problem}")
    st.stop()


# RESULT STATISTICS
a, b, c = st.columns(3)

a.metric(
    "Students listed",
    int((df.status != "UNKNOWN").sum())
)

b.metric(
    "Passed",
    int((df.status == "PASS").sum())
)

c.metric(
    "Failed",
    int((df.status == "FAIL").sum())
)


# FUNNY MODE
roast = st.toggle("Funny mode", value=True)


# STUDENT SEARCH
query = st.text_input(
    "Enter your admission number",
    placeholder="24001A0201",
    max_chars=20
)

adm = re.sub(r"\s", "", query).upper()


if adm:

    hit = df[df.admission_no == adm]

    if hit.empty:

        st.warning(
            "Admission number not found. Check it and try again."
        )

    else:

        row = hit.iloc[0]

        if row.status == "UNKNOWN":

            st.info(
                f"{adm}: not found in the result sheets. "
                "Please confirm with the department."
            )

        else:

            ok = row.status == "PASS"

            fails = [
                s for s in row.failed_subjects.split(";") if s
            ]

            color = "#3dffa2" if ok else "#ff3d81"

            items = "".join(
                f"<li>{s}</li>" for s in fails
            )

            st.markdown(
                f'<div class="card" style="--c:{color}">'
                f'<div>{adm}</div>'
                f'<div class="big">{row.status}</div>'
                f'<div>Failed subjects: <b>{len(fails)}</b></div>'
                f'<ul>{items}</ul></div>',
                unsafe_allow_html=True
            )

            if roast:

                st.subheader(
                    random.Random(adm).choice(MSG[row.status])
                )

            image_path = BASE / "assets" / f"{row.status.lower()}.svg"

            if image_path.is_file():
                st.image(str(image_path))


# ADMIN SECTION
with st.expander("Admin: update result data"):

    secret = os.environ.get("ADMIN_PASSWORD", "")

    if not secret:

        st.caption(
            "Disabled. Set the ADMIN_PASSWORD environment variable to enable it."
        )

    elif st.text_input("Password", type="password") == secret:

        new = st.data_editor(
            df,
            num_rows="dynamic",
            hide_index=True
        )

        if st.button("Save changes"):

            new = new.fillna("")

            err = validate(new)

            if err:

                st.error(err)

            else:

                new.to_csv(CSV, index=False)

                st.success(
                    "Saved. Refresh the page to see it."
                )


# FOOTER
st.caption(
    "Unofficial. Built from photos of the result sheets. "
    "Confirm with the college."
)
