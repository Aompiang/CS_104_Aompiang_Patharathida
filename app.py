from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "change-this-secret"

DB_PATH = os.path.join(os.path.dirname(__file__), "database.db")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_categories(conn):
    return conn.execute("SELECT category_id, name FROM categories ORDER BY name").fetchall()


def get_suppliers(conn):
    return conn.execute("SELECT supplier_id, name FROM suppliers ORDER BY name").fetchall()


@app.route("/")
def index():
    conn = get_db_connection()
    pets = conn.execute(
        """
        SELECT pets.*, categories.name AS category_name, suppliers.name AS supplier_name
        FROM pets
        LEFT JOIN categories ON pets.category_id = categories.category_id
        LEFT JOIN suppliers ON pets.supplier_id = suppliers.supplier_id
        ORDER BY pets.created_at DESC
        """
    ).fetchall()
    conn.close()
    return render_template("index.html", pets=pets)


@app.route("/pet/create", methods=["GET", "POST"])
def create_pet():
    conn = get_db_connection()
    categories = get_categories(conn)
    suppliers = get_suppliers(conn)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category_id = request.form.get("category_id")
        supplier_id = request.form.get("supplier_id")
        age_months = request.form.get("age_months", "0")
        price = request.form.get("price", "0")
        status = request.form.get("status", "Available")
        color = request.form.get("color", "").strip()
        description = request.form.get("description", "").strip()
        photo_url = request.form.get("photo_url", "").strip()

        if not name or not category_id or not supplier_id or not price or not age_months:
            flash("กรุณากรอกข้อมูลให้ครบถ้วน", "danger")
            return render_template(
                "pet_form.html",
                action="Create",
                categories=categories,
                suppliers=suppliers,
                pet=request.form,
            )

        conn.execute(
            "INSERT INTO pets (name, category_id, supplier_id, age_months, price, status, color, description, photo_url) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                name,
                category_id,
                supplier_id,
                int(age_months),
                float(price),
                status,
                color,
                description,
                photo_url,
            ),
        )
        conn.commit()
        conn.close()
        flash("เพิ่มสัตว์เลี้ยงเรียบร้อยแล้ว", "success")
        return redirect(url_for("index"))

    conn.close()
    return render_template(
        "pet_form.html",
        action="Create",
        categories=categories,
        suppliers=suppliers,
        pet=None,
    )


@app.route("/pet/edit/<int:pet_id>", methods=["GET", "POST"])
def edit_pet(pet_id):
    conn = get_db_connection()
    pet = conn.execute("SELECT * FROM pets WHERE pet_id = ?", (pet_id,)).fetchone()
    if pet is None:
        conn.close()
        flash("ไม่พบข้อมูลสัตว์เลี้ยง", "warning")
        return redirect(url_for("index"))

    categories = get_categories(conn)
    suppliers = get_suppliers(conn)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category_id = request.form.get("category_id")
        supplier_id = request.form.get("supplier_id")
        age_months = request.form.get("age_months", "0")
        price = request.form.get("price", "0")
        status = request.form.get("status", "Available")
        color = request.form.get("color", "").strip()
        description = request.form.get("description", "").strip()
        photo_url = request.form.get("photo_url", "").strip()

        if not name or not category_id or not supplier_id or not price or not age_months:
            flash("กรุณากรอกข้อมูลให้ครบถ้วน", "danger")
            return render_template(
                "pet_form.html",
                action="Edit",
                categories=categories,
                suppliers=suppliers,
                pet=request.form,
            )

        conn.execute(
            "UPDATE pets SET name = ?, category_id = ?, supplier_id = ?, age_months = ?, price = ?, status = ?, color = ?, description = ?, photo_url = ? WHERE pet_id = ?",
            (
                name,
                category_id,
                supplier_id,
                int(age_months),
                float(price),
                status,
                color,
                description,
                photo_url,
                pet_id,
            ),
        )
        conn.commit()
        conn.close()
        flash("อัปเดตข้อมูลสัตว์เลี้ยงเรียบร้อยแล้ว", "success")
        return redirect(url_for("index"))

    conn.close()
    return render_template(
        "pet_form.html",
        action="Edit",
        categories=categories,
        suppliers=suppliers,
        pet=pet,
    )


@app.route("/pet/delete/<int:pet_id>", methods=["POST"])
def delete_pet(pet_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM pets WHERE pet_id = ?", (pet_id,))
    conn.commit()
    conn.close()
    flash("ลบสัตว์เลี้ยงเรียบร้อยแล้ว", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
