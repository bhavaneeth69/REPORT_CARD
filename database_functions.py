import mysql.connector
from mysql.connector import Error
import streamlit as st

class DatabaseManager:
    def __init__(self):
        self.connection = None

    def connect_database(self):
        try:
            self.connection = mysql.connector.connect(
                host='localhost',
                database='student_report_db',
                user='root',    # Change if needed
                password='bhavaneeth555'     # Add your password here if any
            )
            if self.connection.is_connected():
                st.success("Connected to database!")
                return True
        except Error as e:
            st.error(f"Cannot connect: {e}")
            return False

    def close_connection(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()

    def add_student(self, name, class_name, section, roll_number, father_name, mother_name, date_of_birth, address):
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                """INSERT INTO Student 
                (name, class, section, roll_number, father_name, mother_name, date_of_birth, address) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (name, class_name, section, roll_number, father_name, mother_name, date_of_birth, address)
            )
            self.connection.commit()
            cursor.close()
            return True, "Student added!"
        except Error as e:
            return False, f"Error: {e}"

    def get_all_students(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM Student ORDER BY class, section, roll_number")
            students = cursor.fetchall()
            cursor.close()
            return students
        except Error as e:
            st.error(f"{e}")
            return []

    def update_student(self, student_id, name, class_name, section, roll_number, father_name, mother_name, date_of_birth, address):
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                """UPDATE Student 
                   SET name=%s, class=%s, section=%s, roll_number=%s, father_name=%s, mother_name=%s, date_of_birth=%s, address=%s
                   WHERE student_id=%s""",
                (name, class_name, section, roll_number, father_name, mother_name, date_of_birth, address, student_id)
            )
            self.connection.commit()
            cursor.close()
            return True, "Student updated!"
        except Error as e:
            return False, f"Error: {e}"

    def delete_student(self, student_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM Student WHERE student_id=%s", (student_id,))
            self.connection.commit()
            cursor.close()
            return True, "Student deleted!"
        except Error as e:
            return False, f"Error: {e}"

    def add_subject(self, subject_name):
        try:
            cursor = self.connection.cursor()
            cursor.execute("INSERT INTO Subject (subject_name) VALUES (%s)", (subject_name,))
            self.connection.commit()
            cursor.close()
            return True, "Subject added!"
        except Error as e:
            return False, f"Error: {e}"

    def get_all_subjects(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM Subject ORDER BY subject_name")
            s = cursor.fetchall()
            cursor.close()
            return s
        except Error as e:
            st.error(f"{e}")
            return []

    def add_exam(self, exam_name, exam_date):
        try:
            cursor = self.connection.cursor()
            cursor.execute("INSERT INTO Exam (exam_name, exam_date) VALUES (%s, %s)", (exam_name, exam_date))
            self.connection.commit()
            cursor.close()
            return True, "Exam added!"
        except Error as e:
            return False, f"Error: {e}"

    def get_all_exams(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM Exam ORDER BY exam_date DESC")
            s = cursor.fetchall()
            cursor.close()
            return s
        except Error as e:
            st.error(f"{e}")
            return []

    def add_marks(self, student_id, subject_id, exam_id, marks):
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT mark_id FROM Marks WHERE student_id=%s AND subject_id=%s AND exam_id=%s", (student_id, subject_id, exam_id))
            exist = cursor.fetchone()
            if exist:
                cursor.execute("UPDATE Marks SET marks_obtained=%s WHERE student_id=%s AND subject_id=%s AND exam_id=%s", (marks, student_id, subject_id, exam_id))
                msg = "Marks updated!"
            else:
                cursor.execute("INSERT INTO Marks (student_id, subject_id, exam_id, marks_obtained) VALUES (%s, %s, %s, %s)", (student_id, subject_id, exam_id, marks))
                msg = "Marks added!"
            self.connection.commit()
            cursor.close()
            return True, msg
        except Error as e:
            return False, f"Error: {e}"

    def get_student_report(self, student_id, exam_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT s.name, s.class, s.section, s.roll_number, sub.subject_name, m.marks_obtained, e.exam_name, e.exam_date
                FROM Student s JOIN Marks m ON s.student_id = m.student_id
                JOIN Subject sub ON m.subject_id = sub.subject_id
                JOIN Exam e ON m.exam_id = e.exam_id
                WHERE s.student_id=%s AND e.exam_id=%s
                ORDER BY sub.subject_name
            ''', (student_id, exam_id))
            rep = cursor.fetchall()
            cursor.close()
            return rep
        except Error as e:
            st.error(f"{e}")
            return []

    def get_all_marks(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT s.name, s.class, s.section, s.roll_number, sub.subject_name, e.exam_name, m.marks_obtained
                FROM Marks m JOIN Student s ON m.student_id = s.student_id
                JOIN Subject sub ON m.subject_id = sub.subject_id
                JOIN Exam e ON m.exam_id = e.exam_id
                ORDER BY s.class, s.section, s.roll_number
            ''')
            mk = cursor.fetchall()
            cursor.close()
            return mk
        except Error as e:
            st.error(f"{e}")
            return []
