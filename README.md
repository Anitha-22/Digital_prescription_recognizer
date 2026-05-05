# Digital Prescription Recognizer (Mini Project)

## 📌 Project Overview
The Digital Prescription Recognizer is a web-based application that helps users understand medical prescriptions easily. Users can upload a prescription image or enter medicine names manually to get usage details in their preferred language.

---

## 🎯 Features
- Upload prescription image
- Extract text using OCR
- Enter medicine name manually
- Translate medicine usage into multiple languages
- Convert text into audio (voice guidance)
- Find nearby hospital and doctor details
- User registration and login system

---

## 🛠 Technologies Used
- Frontend: HTML, CSS
- Backend: Python (Flask)
- OCR: Tesseract OCR (pytesseract)
- Translation: Googletrans
- Text-to-Speech: gTTS
- Database: CSV file

---

## ⚙️ How It Works
1. User uploads a prescription image or enters medicine name.
2. System extracts text using OCR.
3. Medicine usage is identified from stored data.
4. Output is translated into selected language.
5. Audio is generated for better understanding.

---

## 📂 Project Structure

project-folder/
│── app.py
│── templates/
│ ├── home.html
│ ├── convertor.html
│ ├── contact.html
│ ├── login.html
│ ├── register.html
│── static/
│── medicine_data.csv
│── doctor_data.csv


---

## 🚀 How to Run the Project
1. Install required libraries:

pip install flask pytesseract pillow googletrans==4.0.0-rc1 gtts


2. Install Tesseract OCR and set path:

pytesseract.pytesseract.tesseract_cmd = "YOUR_PATH"


3. Run the application:

python app.py


4. Open browser:

http://127.0.0.1:5000/


---

## 📌 Limitations
- Uses CSV instead of database
- OCR accuracy depends on image quality
- Limited medicine dataset

---

## 🔮 Future Improvements
- Use database (SQLite/MySQL)
- Add medicine purchase system
- Improve OCR accuracy
- Add mobile-friendly UI

---

## 👩‍💻 Author
Final Year Student – IT Field