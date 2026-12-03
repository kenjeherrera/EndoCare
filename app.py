from flask import Flask, render_template, url_for, redirect, request
from database import initialize_database, get_connection
import sqlite3

app = Flask(__name__)

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

@app.route("/patients/register", methods=["GET", "POST"])
def register_patient():

    if request.method == "POST":

        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        date_of_birth = request.form.get("date_of_birth", "").strip()
        sex = request.form.get("sex", "").strip()
        contact_number = request.form.get("contact_number", "").strip()
        address = request.form.get("address", "").strip()

        if not first_name or not last_name:
            return render_template(
                "register_patient.html",
                error="First name and last name are required."
            )

        connection = get_connection()

        try:
            connection.execute("""
                INSERT INTO patients (
                    first_name,
                    last_name,
                    date_of_birth,
                    sex,
                    contact_number,
                    address
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                first_name,
                last_name,
                date_of_birth or None,
                sex or None,
                contact_number or None,
                address or None
            ))

            connection.commit()

            return redirect(url_for("register_patient", success=1))

        except sqlite3.Error as error:
            connection.rollback()
            return render_template(
                "register_patient.html",
                error="Unable to register patient. Please try again."
            )

        finally:
            connection.close()

    success = request.args.get("success")

    return render_template(
        "register_patient.html",
        success=success
    )



@app.route("/patients")
def patients():

    search_query = request.args.get("search", "").strip()

    connection = get_connection()

    try:

        if search_query:

            search_value = f"%{search_query}%"

            patient_list = connection.execute("""
                SELECT *
                FROM patients
                WHERE CAST(patient_id AS TEXT) LIKE ?
                OR first_name LIKE ?
                OR last_name LIKE ?
                OR (first_name || ' ' || last_name) LIKE ?
                OR contact_number LIKE ?
                ORDER BY patient_id DESC
            """, (
                search_value,
                search_value,
                search_value,
                search_value,
                search_value
            )).fetchall()

        else:

            patient_list = connection.execute("""
                SELECT *
                FROM patients
                ORDER BY patient_id DESC
            """).fetchall()

    finally:
        connection.close()

    return render_template(
        "patients.html",
        patients=patient_list,
        search_query=search_query
    )
@app.route("/patients/<int:patient_id>")
def patient_profile(patient_id):

    connection = get_connection()

    try:
        patient = connection.execute("""
            SELECT *
            FROM patients
            WHERE patient_id = ?
        """, (patient_id,)).fetchone()

    finally:
        connection.close()

    if patient is None:
        return "Patient not found", 404

    return render_template(
        "patient_profile.html",
        patient=patient
    )
@app.route("/patients/<int:patient_id>/edit", methods=["GET", "POST"])
def edit_patient(patient_id):

    connection = get_connection()

    try:
        patient = connection.execute("""
            SELECT *
            FROM patients
            WHERE patient_id = ?
        """, (patient_id,)).fetchone()

        if patient is None:
            return "Patient not found", 404

        if request.method == "POST":

            first_name = request.form.get("first_name", "").strip()
            last_name = request.form.get("last_name", "").strip()
            date_of_birth = request.form.get("date_of_birth", "").strip()
            sex = request.form.get("sex", "").strip()
            contact_number = request.form.get("contact_number", "").strip()
            address = request.form.get("address", "").strip()

            if not first_name or not last_name:
                return "First name and last name are required.", 400

            connection.execute("""
                UPDATE patients
                SET first_name = ?,
                    last_name = ?,
                    date_of_birth = ?,
                    sex = ?,
                    contact_number = ?,
                    address = ?
                WHERE patient_id = ?
            """, (
                first_name,
                last_name,
                date_of_birth or None,
                sex or None,
                contact_number or None,
                address or None,
                patient_id
            ))

            connection.commit()

            return redirect(url_for(
                "patient_profile",
                patient_id=patient_id
            ))

    finally:
        connection.close()

    return render_template("edit_patient.html", patient=patient)
@app.route("/patients/<int:patient_id>/delete", methods=["POST"])
def delete_patient(patient_id):

    connection = get_connection()

    try:
        connection.execute("""
            DELETE FROM patients
            WHERE patient_id = ?
        """, (patient_id,))

        connection.commit()

    except sqlite3.Error as error:
        connection.rollback()
        return "Unable to delete patient. This patient may have existing records.", 400

    finally:
        connection.close()

    return redirect(url_for("patients"))



if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)
