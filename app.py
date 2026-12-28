import os
import random
import re
from pathlib import Path

import pandas as pd
import streamlit as st


# PAGE SETTINGS
st.set_page_config(
    page_title="EEE 3-1 RESULTS 2026",
    page_icon="🎮",
    layout="centered"
)


# FILE LOCATION
BASE = Path(__file__).resolve().parent

POSSIBLE_PATHS = [
    BASE / "data" / "students.csv",
    BASE / "students.csv",
    BASE / "Data" / "students.csv"
]

CSV = next((p for p in POSSIBLE_PATHS if p.is_file()), None)


# CSS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bungee&family=Space+Grotesk:wght@400;700&display=swap');

.stApp {
    background: radial-gradient(circle at 50% -10%, #2b1b5e, #0d0a1f 60%);
    color: #f2efff;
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
</style>

<h1 class="title">EEE 3-1 RESULTS 2026</h1>
""", unsafe_allow_html=True)


# LOAD DATA
if CSV is None:

    st.error("students.csv file not found!")

    st.write("Application location:", str(BASE))

    st.write("Available files:")

    for file in BASE.rglob("*"):
        if file.is_file():
            st.write(str(file.relative_to(BASE)))

    st.stop()


COLS = ["admission_no", "status", "failed_subjects"]


# VALIDATION
def validate(data):

    if list(data.columns) != COLS:
        return "Columns must be: " + ", ".join(COLS)

    if data.admission_no.duplicated().any():
        return "Duplicate admission numbers found."

    if not data.admission_no.str.fullmatch(r"\d{5}A\d{4}").all():
        return "Invalid admission number found."

    if not data.status.isin(["PASS", "FAIL", "UNKNOWN"]).all():
        return "Status must be PASS, FAIL or UNKNOWN."

    if ((data.status == "FAIL") !=
            (data.failed_subjects.str.strip() != "")).any():
        return "Only FAIL rows, and every FAIL row, must list failed subjects."

    return None


# READ CSV
try:

    df = pd.read_csv(CSV, dtype=str).fillna("")

    error = validate(df)

    if error:
        st.error(error)
        st.stop()

except Exception as e:

    st.error("Unable to read result file.")
    st.code(str(e))
    st.stop()


# FUNNY MESSAGES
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
    ]
}


# STATISTICS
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
