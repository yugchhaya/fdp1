import streamlit as st
import sqlite3
import pandas as pd
from typing import List, Tuple

# Path to SQLite database file
DB_FILE = "data.db"

# -------------------------
# Database helper functions
# -------------------------

def get_connection():
	"""Return a new SQLite connection."""
	return sqlite3.connect(DB_FILE, check_same_thread=False)


def create_table() -> None:
	"""Create the students table if it does not exist."""
	conn = get_connection()
	c = conn.cursor()
	c.execute(
		"""
		CREATE TABLE IF NOT EXISTS students (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			name TEXT NOT NULL,
			age INTEGER,
			email TEXT
		)
		"""
	)
	conn.commit()
	conn.close()


def insert_student(name: str, age: int, email: str) -> None:
	"""Insert a new student record."""
	conn = get_connection()
	c = conn.cursor()
	c.execute(
		"INSERT INTO students (name, age, email) VALUES (?, ?, ?)",
		(name, age if age != "" else None, email),
	)
	conn.commit()
	conn.close()


def view_students() -> pd.DataFrame:
	"""Return all student records as a pandas DataFrame."""
	conn = get_connection()
	df = pd.read_sql_query("SELECT * FROM students", conn)
	conn.close()
	return df


def get_id_name_pairs() -> List[Tuple[int, str]]:
	"""Return list of (id, name) tuples for select boxes."""
	conn = get_connection()
	c = conn.cursor()
	c.execute("SELECT id, name FROM students ORDER BY id")
	rows = c.fetchall()
	conn.close()
	return rows


def get_student_by_id(student_id: int) -> dict:
	"""Fetch a single student record by id. Returns dict or empty dict."""
	conn = get_connection()
	c = conn.cursor()
	c.execute("SELECT id, name, age, email FROM students WHERE id = ?", (student_id,))
	row = c.fetchone()
	conn.close()
	if row:
		return {"id": row[0], "name": row[1], "age": row[2], "email": row[3]}
	return {}


def update_student(student_id: int, name: str, age: int, email: str) -> None:
	"""Update a student record."""
	conn = get_connection()
	c = conn.cursor()
	c.execute(
		"UPDATE students SET name = ?, age = ?, email = ? WHERE id = ?",
		(name, age if age != "" else None, email, student_id),
	)
	conn.commit()
	conn.close()


def delete_student(student_id: int) -> None:
	"""Delete a student record by id."""
	conn = get_connection()
	c = conn.cursor()
	c.execute("DELETE FROM students WHERE id = ?", (student_id,))
	conn.commit()
	conn.close()


# -------------------------
# Streamlit application
# -------------------------


def main():
	# Ensure DB and table exist on startup
	create_table()

	st.set_page_config(page_title="Student CRUD (SQLite)", layout="centered")
	st.title("Student CRUD App with SQLite")
	st.markdown("Simple Streamlit app demonstrating full Create / Read / Update / Delete.")

	# Tabs for each CRUD section
	tab_create, tab_read, tab_update, tab_delete = st.tabs([
		"Create",
		"Read",
		"Update",
		"Delete",
	])

	# -----------------
	# Create
	# -----------------
	with tab_create:
		st.header("Add New Student")
		with st.form("create_form", clear_on_submit=True):
			name = st.text_input("Name", max_chars=100)
			age = st.text_input("Age (number)")
			email = st.text_input("Email")
			submitted = st.form_submit_button("Add")

			if submitted:
				if not name.strip():
					st.error("Name is required.")
				else:
					# convert age safely
					try:
						age_val = int(age) if age.strip() != "" else None
					except ValueError:
						st.error("Age must be a number or left blank.")
						age_val = None

					insert_student(name.strip(), age_val, email.strip())
					st.success("Student added successfully.")

	# -----------------
	# Read
	# -----------------
	with tab_read:
		st.header("All Students")
		df = view_students()
		if df.empty:
			st.info("No records found. Add students in the Create tab.")
		else:
			# Show the dataframe
			st.dataframe(df)

	# -----------------
	# Update
	# -----------------
	with tab_update:
		st.header("Update a Student")
		pairs = get_id_name_pairs()
		if not pairs:
			st.info("No records available to update.")
		else:
			# Build a mapping for selection display
			options = [f"{r[0]} - {r[1]}" for r in pairs]
			choice = st.selectbox("Select student to edit", options)
			selected_id = int(choice.split(" - ")[0])

			# Fetch current values to prefill the form
			student = get_student_by_id(selected_id)
			if student:
				with st.form("update_form"):
					new_name = st.text_input("Name", value=student.get("name", ""))
					new_age = st.text_input("Age (number)", value=str(student.get("age", "")))
					new_email = st.text_input("Email", value=student.get("email", ""))
					save = st.form_submit_button("Save changes")

					if save:
						if not new_name.strip():
							st.error("Name cannot be empty.")
						else:
							try:
								age_val = int(new_age) if new_age.strip() != "" else None
							except ValueError:
								st.error("Age must be a number or left blank.")
								age_val = None

							update_student(selected_id, new_name.strip(), age_val, new_email.strip())
							st.success("Student updated successfully.")

	# -----------------
	# Delete
	# -----------------
	with tab_delete:
		st.header("Delete a Student")
		pairs = get_id_name_pairs()
		if not pairs:
			st.info("No records available to delete.")
		else:
			options = [f"{r[0]} - {r[1]}" for r in pairs]
			choice = st.selectbox("Select student to delete", options)
			del_id = int(choice.split(" - ")[0])

			st.write("Selected ID:", del_id)
			if st.button("Delete"):
				delete_student(del_id)
				st.success("Student deleted.")


if __name__ == "__main__":
	main()