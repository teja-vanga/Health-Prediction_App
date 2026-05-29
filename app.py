import streamlit as st
import sqlite3
import pandas as pd
from datetime import date
import re

# DATABASE
conn = sqlite3.connect('health.db', check_same_thread=False)
c = conn.cursor()

# TABLE
c.execute("""
CREATE TABLE IF NOT EXISTS patients(
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT,
dob TEXT,
email TEXT,
glucose REAL,
haemoglobin REAL,
cholesterol REAL,
remarks TEXT
)
""")
conn.commit()

# AI Prediction
def predict_health(glucose, haemoglobin, cholesterol):

    if glucose > 140 or cholesterol > 240:
        return "High Risk - Possible Diabetes/Heart Risk"

    elif haemoglobin < 12:
        return "Possible Anaemia Risk"

    else:
        return "Normal / Low Risk"

st.title("Health Prediction Application")

menu = ["Create","View","Update","Delete"]
choice = st.sidebar.selectbox("Menu", menu)

# CREATE
if choice == "Create":

    st.subheader("Add Patient Record")

    name = st.text_input("Full Name")

    dob = st.date_input(
        "Date of Birth",
        min_value=date(1950,1,1),
        max_value=date.today()
    )

    email = st.text_input("Email")

    glucose = st.number_input("Glucose", min_value=0.0)
    haemoglobin = st.number_input("Haemoglobin", min_value=0.0)
    cholesterol = st.number_input("Cholesterol", min_value=0.0)

    if st.button("Submit"):

        if not name.strip():
            st.error("Name is required")

        elif not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            st.error("Invalid Email Format")

        else:

            remarks = predict_health(
                glucose,
                haemoglobin,
                cholesterol
            )

            c.execute("""
            INSERT INTO patients
            (name,dob,email,glucose,haemoglobin,cholesterol,remarks)
            VALUES (?,?,?,?,?,?,?)
            """,
            (
                name,
                str(dob),
                email,
                glucose,
                haemoglobin,
                cholesterol,
                remarks
            ))

            conn.commit()

            st.success("Record Added Successfully")

# VIEW
elif choice == "View":

    st.subheader("All Patient Records")

    df = pd.read_sql(
        "SELECT * FROM patients",
        conn
    )

    st.dataframe(df)

# UPDATE
elif choice == "Update":

    st.subheader("Update Patient Record")

    df = pd.read_sql(
        "SELECT * FROM patients",
        conn
    )

    if not df.empty:

        record_id = st.selectbox(
            "Select ID",
            df["id"]
        )

        selected = df[df["id"] == record_id].iloc[0]

        new_name = st.text_input(
            "Full Name",
            selected["name"]
        )

        new_email = st.text_input(
            "Email",
            selected["email"]
        )

        new_glucose = st.number_input(
            "Glucose",
            value=float(selected["glucose"])
        )

        new_haemoglobin = st.number_input(
            "Haemoglobin",
            value=float(selected["haemoglobin"])
        )

        new_cholesterol = st.number_input(
            "Cholesterol",
            value=float(selected["cholesterol"])
        )

        if st.button("Update"):

            if not re.match(r"[^@]+@[^@]+\.[^@]+", new_email):
                st.error("Invalid Email Format")

            else:

                remarks = predict_health(
                    new_glucose,
                    new_haemoglobin,
                    new_cholesterol
                )

                c.execute("""
                UPDATE patients
                SET
                name=?,
                email=?,
                glucose=?,
                haemoglobin=?,
                cholesterol=?,
                remarks=?
                WHERE id=?
                """,
                (
                    new_name,
                    new_email,
                    new_glucose,
                    new_haemoglobin,
                    new_cholesterol,
                    remarks,
                    record_id
                ))

                conn.commit()

                st.success("Updated Successfully")

    else:
        st.warning("No records available")

# DELETE
elif choice == "Delete":

    st.subheader("Delete Record")

    ids = pd.read_sql(
        "SELECT id FROM patients",
        conn
    )

    if not ids.empty:

        record_id = st.selectbox(
            "Select ID",
            ids["id"]
        )

        if st.button("Delete"):

            c.execute("""
            DELETE FROM patients
            WHERE id=?
            """,
            (record_id,))

            conn.commit()

            st.success("Deleted Successfully")

    else:
        st.warning("No records available")