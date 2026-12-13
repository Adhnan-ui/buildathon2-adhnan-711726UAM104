
import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(
    page_title="Student Mark Management",
    page_icon="🎓",
    layout="wide"
)

FILE = "students.csv"

st.title("🎓 Student Mark Management System")
st.write("Manage student details and academic performance")

# Load student data
if os.path.exists(FILE):
    df = pd.read_csv(FILE)
else:
    df = pd.DataFrame(columns=[
        "Roll No", "Name", "Department",
        "Python", "Maths", "Chemistry",
        "Total", "Average", "Result"
    ])

# Sidebar
menu = st.sidebar.selectbox(
    "Choose Menu",
    ["Dashboard", "Add Student", "View Students", "Delete Student"]
)

# Add Student
if menu == "Add Student":

    st.header("➕ Add Student Details")

    with st.form("student_form"):

        roll = st.text_input("Roll Number")
        name = st.text_input("Student Name")
        dept = st.selectbox(
            "Department",
            ["CSE", "IT", "ECE", "EEE", "MECH"]
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            python = st.number_input(
                "Python Marks", 0, 100
            )

        with col2:
            maths = st.number_input(
                "Maths Marks", 0, 100
            )

        with col3:
            chemistry = st.number_input(
                "Chemistry Marks", 0, 100
            )

        submit = st.form_submit_button("Save Student")

        if submit:

            if not roll or not name:
                st.error("Please enter Roll Number and Name")

            elif roll in df["Roll No"].astype(str).values:
                st.error("Roll Number already exists")

            else:
                total = python + maths + chemistry
                average = total / 3

                result = "Pass" if min(
                    python, maths, chemistry
                ) >= 40 else "Fail"

                new_student = pd.DataFrame([{
                    "Roll No": roll,
                    "Name": name,
                    "Department": dept,
                    "Python": python,
                    "Maths": maths,
                    "Chemistry": chemistry,
                    "Total": total,
                    "Average": round(average, 2),
                    "Result": result
                }])

                df = pd.concat(
                    [df, new_student],
                    ignore_index=True
                )

                df.to_csv(FILE, index=False)

                st.success("Student details saved successfully!")

# View Students
elif menu == "View Students":

    st.header("📋 Student Records")

    if df.empty:
        st.info("No student records available")

    else:
        search = st.text_input("Search Student by Name")

        if search:
            display_df = df[
                df["Name"].str.contains(
                    search, case=False, na=False
                )
            ]
        else:
            display_df = df

        st.dataframe(display_df, use_container_width=True)

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Student Report",
            csv,
            "student_report.csv",
            "text/csv"
        )

# Delete Student
elif menu == "Delete Student":

    st.header("🗑️ Delete Student Record")

    if df.empty:
        st.info("No records available")

    else:
        roll = st.selectbox(
            "Select Roll Number",
            df["Roll No"].astype(str).tolist()
        )

        if st.button("Delete Record"):

            df = df[
                df["Roll No"].astype(str) != roll
            ]

            df.to_csv(FILE, index=False)

            st.success("Student record deleted successfully!")
            st.rerun()

# Dashboard
elif menu == "Dashboard":

    st.header("📊 Student Dashboard")

    if df.empty:
        st.warning("Please add student details first")

    else:
        total_students = len(df)
        passed = len(df[df["Result"] == "Pass"])
        failed = len(df[df["Result"] == "Fail"])
        average = round(df["Average"].mean(), 2)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Students", total_students)
        col2.metric("Passed", passed)
        col3.metric("Failed", failed)
        col4.metric("Class Average", average)

        st.subheader("Department-wise Students")

        dept_chart = px.pie(
            df,
            names="Department",
            title="Students by Department"
        )

        st.plotly_chart(
            dept_chart,
            use_container_width=True
        )

        st.subheader("Student Average Marks")

        marks_chart = px.bar(
            df,
            x="Name",
            y="Average",
            color="Result",
            title="Student Performance"
        )

        st.plotly_chart(
            marks_chart,
            use_container_width=True
        )

st.sidebar.markdown("---")
st.sidebar.write("Student Mark Management System")
st.sidebar.write("Python + Streamlit")
