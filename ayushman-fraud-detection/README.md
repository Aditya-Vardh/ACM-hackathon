# SwasthyaGuard — Setup & Execution Guide

Welcome to **SwasthyaGuard**, the next-generation AI-powered healthcare fraud detection and audit platform designed for Ayushman Bharat PM-JAY.

This guide will walk you through exactly how to configure, run, and access the application from scratch.

---

## 🛠 Prerequisites

Before starting, ensure you have the following installed on your machine:
1.  **Python 3.9+**
2.  **MySQL Server** (Running locally or remotely)

---

## 🚀 Step 1: Install Dependencies

Open your terminal (PowerShell or CMD) and navigate to the project directory:

```bash
cd C:\Users\adity\Downloads\SwasthyaGuard\ayushman-fraud-detection
```

Install all required Python packages:

```bash
pip install -r requirements.txt
```

*(If `requirements.txt` is missing, run: `pip install streamlit pandas plotly scikit-learn mysql-connector-python sqlalchemy fpdf2`)*

---

## ⚙️ Step 2: Configuration

You need to connect the application to your MySQL database.

1.  Open the file: `backend/config.py`
2.  Update the **DB_PASSWORD** with your actual MySQL password. Assuming your password is "avardhan24", it should look like this:
    ```python
    DB_HOST     = "localhost"
    DB_USER     = "root"
    DB_PASSWORD = "avardhan24"  # <-- Make sure your password is in quotes here
    DB_NAME     = "swasthya_guard"
    DB_PORT     = 3306
    ```
3.  (Optional) Provide an OpenAI API Key for the chatbot in `AI_API_KEY`.

---

## 🗄️ Step 3: Initialize the Database

Before starting the dashboard, you must generate the synthetic healthcare data and load it into your MySQL database. 

Run the setup script from the main folder:

```bash
python backend/db_setup.py
```
*You should see a message confirming the tables were created and 500+ records were inserted successfully. If you get an "Access Denied" error, double-check that you added your password to `config.py` in Step 2.*

---

## 🖥️ Step 4: Run the Dashboard

Now that everything is installed and your database is ready, launch the SwasthyaGuard web interface.

Make sure you are still in the main `ayushman-fraud-detection` folder, then run:

```bash
python -m streamlit run dashboard/app.py
```

### Accessing the Dashboard
Once the server starts, it will automatically open your web browser. If it doesn't, manually open your browser and go to:
👉 **[http://localhost:8501](http://localhost:8501)** (or http://localhost:8503 if 8501 is taken).
