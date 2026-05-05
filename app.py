from flask import Flask, render_template, request, redirect, url_for, session, flash
from gtts import gTTS
from PIL import Image
import pytesseract
from googletrans import Translator
import csv
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "your-secret-key"

# Tesseract Path
pytesseract.pytesseract.tesseract_cmd = r"C:\\Program Files\\Tesseract-OCR\\tesseract.exe"

translator = Translator()

# Dummy data for shop
users = {}  # {username: hashed_password}
medicines = [
    {"id": 1, "name": "Paracetamol", "price": 50},
    {"id": 2, "name": "Aspirin", "price": 80},
    {"id": 3, "name": "Ibuprofen", "price": 120},
    {"id": 4, "name": "Antibiotic", "price": 150},
]
carts = {}  # {username: [ {id, name, price, qty}, ... ]}

# Load datasets
def load_medicine_data():
    medicine_data = {}
    with open('medicine_data.csv', mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            medicine_data[row['medicine'].lower()] = row['usage']
    return medicine_data

def load_doctor_data():
    doctor_data = []
    with open('doctor_data.csv', mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            doctor_data.append(row)
    return doctor_data

medicine_data = load_medicine_data()
doctor_data = load_doctor_data()

# ---------- ROUTES ----------
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/convertor', methods=['GET', 'POST'])
def convertor():
    extracted_text = None
    translated_text = None
    audio_path = None

    if request.method == 'POST':
        file = request.files.get('prescription_image')
        manual_text = request.form.get('manual_text', '').strip()
        language = request.form.get('language', 'en')

        # Decide input source: manual text or image
        if manual_text:
            # User typed medicine names
            extracted_text = manual_text
        elif file and file.filename:
            # User uploaded an image
            image_path = 'uploaded_image.png'
            file.save(image_path)
            extracted_text = pytesseract.image_to_string(Image.open(image_path))
            os.remove(image_path)
        else:
            # Nothing provided
            extracted_text = None

        # If we have some text (from either source)
        if extracted_text:
            matched_usages = [
                f"{med}: {usage}"
                for med, usage in medicine_data.items()
                if med.lower() in extracted_text.lower()
            ]
            usage_details = '\n'.join(matched_usages)

            if usage_details:
                translated_text = translator.translate(usage_details, dest=language).text

                # Generate audio file only if translation exists
                tts = gTTS(text=translated_text, lang=language)
                audio_path = 'static/usage_audio.mp3'
                tts.save(audio_path)

    return render_template(
        'convertor.html',
        extracted_text=extracted_text,
        translated_text=translated_text,
        audio_path=audio_path
    )


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    doctor_info = "No doctor details found."
    if request.method == 'POST':
        location = request.form.get('location').lower()
        for doctor in doctor_data:
            if doctor['location'].lower() == location:
                doctor_info = doctor
                break
    return render_template('contact.html', doctor_info=doctor_info)

# Shop Routes
@app.route("/shop")
def shop():
    if "username" not in session:
        flash("Please login to shop.")
        return redirect(url_for("login"))
    return render_template("shop.html", medicines=medicines)

@app.route("/add_to_cart/<int:med_id>")
def add_to_cart(med_id):
    if "username" not in session:
        flash("Please login first.")
        return redirect(url_for("login"))
    username = session["username"]
    med = next((m for m in medicines if m["id"] == med_id), None)
    if med:
        if username not in carts:
            carts[username] = []
        for item in carts[username]:
            if item["id"] == med_id:
                item["qty"] += 1
                break
        else:
            carts[username].append({"id": med["id"], "name": med["name"], "price": med["price"], "qty": 1})
    flash(f"{med['name']} added to cart!")
    return redirect(url_for("shop"))

@app.route("/cart")
def cart():
    if "username" not in session:
        return redirect(url_for("login"))
    username = session["username"]
    user_cart = carts.get(username, [])
    total = sum(item["price"] * item["qty"] for item in user_cart)
    return render_template("cart.html", cart=user_cart, total=total)

@app.route("/remove/<int:med_id>")
def remove_item(med_id):
    if "username" in session:
        username = session["username"]
        if username in carts:
            carts[username] = [item for item in carts[username] if item["id"] != med_id]
    return redirect(url_for("cart"))

@app.route("/checkout")
def checkout():
    if "username" not in session:
        return redirect(url_for("login"))
    username = session["username"]
    carts[username] = []
    flash("Purchase successful! Thank you for shopping.")
    return redirect(url_for("shop"))

# Authentication
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username in users and check_password_hash(users[username], password):
            session["username"] = username
            flash("Login successful!")
            return redirect(url_for("home"))
        else:
            flash("Invalid credentials.")
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])
        if username in users:
            flash("Username already exists.")
        else:
            users[username] = password
            flash("Registered successfully! Please login.")
            return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("Logged out successfully.")
    return redirect(url_for("home"))

if __name__ == '__main__':
    app.run(debug=True)
