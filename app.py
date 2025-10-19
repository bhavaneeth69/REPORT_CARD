import streamlit as st
from database_functions import DatabaseManager
import pandas as pd
from datetime import date
import plotly.express as px

db = DatabaseManager()
db.connect_database()

st.title("Student Report Card Management System 🏅")

menu = st.sidebar.selectbox(
    "Choose a page",
    ["Home", "Students", "Subjects", "Exams", "Marks", "Reports"]
)

if menu == "Home":
    st.write("Welcome to your own smart report card system!")
    st.write("Use the sidebar to add/view students, subjects, exams, marks, and reports.")

elif menu == "Students":
    st.header("Manage Students 🧑‍🎓")
    tab1, tab2, tab3, tab4 = st.tabs(["Add", "View", "Edit", "Delete"])

    # ---- ADD STUDENT ----
    with tab1:
        name = st.text_input("Name")
        class_name = st.text_input("Class (e.g. 12)")
        section = st.text_input("Section (A/B/C/D)")
        roll_number = st.text_input("Roll Number (e.g. 12A01)")
        father_name = st.text_input("Father Name")
        mother_name = st.text_input("Mother Name")
        dob = st.date_input(
            "Date of Birth", 
            min_value=date(2000, 1, 1), 
            max_value=date(2040, 12, 31)
        )
        address = st.text_area("Address")
        if st.button("Add Student"):
            suc, msg = db.add_student(
                name, class_name, section, roll_number, father_name, mother_name, dob, address)
            if suc:
                st.success(msg)
                st.balloons()
            else:
                st.error(msg)

    # ---- VIEW STUDENTS ----
    with tab2:
        students = db.get_all_students()
        search = st.text_input("Search by name, class, or roll no")
        filtered = [
            s for s in students 
            if search.lower() in s[1].lower() or
               search.lower() in s[2].lower() or
               search.lower() in s[4].lower()
        ] if search else students
        st.table(pd.DataFrame(
            filtered, 
            columns=["ID", "Name", "Class", "Section", "Roll No", "Father", "Mother", "DOB", "Address"]
        ))

    # ---- EDIT STUDENT ----
    with tab3:
        students = db.get_all_students()
        ids = [s for s in students]
        sid = st.selectbox("Select Student to Edit", ids, format_func=lambda s: f"{s[1]} - {s[4]}")
        name = st.text_input("New Name")
        class_name = st.text_input("New Class")
        section = st.text_input("New Section")
        roll_number = st.text_input("New Roll No")
        father_name = st.text_input("New Father Name")
        mother_name = st.text_input("New Mother Name")
        dob = st.date_input(
            "New Date of Birth", 
            min_value=date(2000, 1, 1), 
            max_value=date(2040, 12, 31)
        )
        address = st.text_area("New Address")
        if st.button("Update"):
            suc, msg = db.update_student(
                sid[0], name, class_name, section, roll_number, father_name, mother_name, dob, address)
            if suc:
                st.success(msg)
            else:
                st.error(msg)

    # ---- DELETE STUDENT ----
    with tab4:
        students = db.get_all_students()
        ids = [s for s in students]
        sid = st.selectbox("Select Student to Delete", ids, format_func=lambda s: f"{s[1]} - {s[4]}")
        if st.button("Delete"):
            suc, msg = db.delete_student(sid[0])
            if suc:
                st.success(msg)
            else:
                st.error(msg)

elif menu == "Subjects":
    st.header("Subjects 📚")
    tab1, tab2 = st.tabs(["Add", "View"])
    with tab1:
        sn = st.text_input("Subject Name")
        if st.button("Add Subject"):
            suc, msg = db.add_subject(sn)
            if suc:
                st.success(msg)
                st.balloons()
            else:
                st.error(msg)
    with tab2:
        s = db.get_all_subjects()
        st.table(pd.DataFrame(s, columns=["ID", "Subject Name"]))

elif menu == "Exams":
    st.header("Exams 📝")
    tab1, tab2 = st.tabs(["Add", "View"])
    with tab1:
        n = st.text_input("Exam Name")
        d = st.date_input("Exam Date", value=date.today())
        if st.button("Add Exam"):
            if n: 
                suc, msg = db.add_exam(n, d)
                if suc:
                    st.success(msg)
                    st.balloons()
                else:
                    st.error(msg)
    with tab2:
        e = db.get_all_exams()
        st.table(pd.DataFrame(e, columns=["ID", "Exam Name", "Date"]))

elif menu == "Marks":
    st.header("Marks 📊")
    st.info("Add/Update a student's marks")
    students = db.get_all_students()
    subjects = db.get_all_subjects()
    exams = db.get_all_exams()
    if not students or not subjects or not exams:
        st.warning("Please add students, subjects and exams first.")
    else:
        stu = st.selectbox("Student", students, format_func=lambda s: f"{s[1]} - {s[4]}")
        sub = st.selectbox("Subject", subjects, format_func=lambda s: f"{s[1]}")
        ex = st.selectbox("Exam", exams, format_func=lambda e: f"{e[1]}")
        m = st.number_input("Marks Obtained", min_value=0)
        if st.button("Add/Update Marks"):
            suc, msg = db.add_marks(stu[0], sub[0], ex[0], m)
            if suc:
                st.success(msg)
                st.balloons()
            else:
                st.error(msg)

elif menu == "Reports":
    st.header("Report Cards 📈")
    students = db.get_all_students()
    exams = db.get_all_exams()
    if not students or not exams:
        st.warning("Add students/exams first.")
    else:
        stu = st.selectbox("Student", students, format_func=lambda s: f"{s[1]} - {s[4]}")
        ex = st.selectbox("Exam", exams, format_func=lambda e: f"{e[1]}")
        if st.button("Show Report"):
            rep = db.get_student_report(stu[0], ex[0])
            if rep:
                df = pd.DataFrame(rep, columns=["Name", "Class", "Section", "Roll No", "Subject", "Marks", "Exam", "Date"])
                st.table(df)
                # Cool: Colorful bar chart!
                fig = px.bar(df, x="Subject", y="Marks", color="Marks", title=f"Performance in {ex[1]}")
                st.plotly_chart(fig)
            else:
                st.warning("No data available.")

db.close_connection()
