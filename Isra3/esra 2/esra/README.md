# MEC Digital Lost & Found System 🎓📦

A premium, modern, and robust Full-Stack Web Application designed for Middle East College to digitize lost and found workflows. Built with Python (Flask), custom Glassmorphic CSS, dynamic JavaScript, and MongoDB.

---

## 🌟 Key Features
- **Beautiful Homepage**: Displays real-time metrics (Active Lost Reports, Safekeeping Counts, Returned success counters).
- **Interactive Submission Form**: Fully responsive form featuring HTML5 validations and JS image drag-and-drop file uploads.
- **Search Repository**: An advanced item search grid supporting full-text filter keywords (case-insensitive regex) and type drop-down filtering.
- **Security Dashboard**: A complete management table allowing security teams to update statuses (Lost ➔ Found ➔ Returned) instantly via high-speed background AJAX.
- **Smart Fallback Engine**: Automatically switches to a thread-safe in-memory fallback if a MongoDB connection is not available, guaranteeing immediate 100% runability!

---

## ⚙️ Local Setup Guide

### 1. Prerequisites
Ensure you have the following installed on your device:
- **Python 3.8+**
- **pip** (Python package manager)
- *(Optional but Recommended)* **MongoDB Compass** or an Atlas Cloud account.

### 2. Setup Directory & Environment
Navigate to the project directory in your terminal (PowerShell):
```bash
cd "c:\Users\saraa\Downloads\esra 2\esra"
```

Create a virtual environment to keep dependencies clean:
```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\activate
```

### 3. Install Dependencies
Install the required libraries using pip:
```bash
pip install -r requirements.txt
```

### 4. Configure Variables (Optional)
By default, the app uses standard local MongoDB ports. If using a cloud cluster:
1. Duplicate `.env.example` and rename it to `.env`.
2. Edit `MONGO_URI` and paste your MongoDB connection string.
   *Example: `MONGO_URI=mongodb+srv://<username>:<password>@cluster0.mongodb.net/`*
3. If you want the app to refuse startup when MongoDB is unavailable, set `REQUIRE_MONGO=True`.

### 5. Run the Application 🚀
Launch the development server using:
```bash
python app.py
```

Open your web browser and visit:
### 👉 **[http://127.0.0.1:5001/](http://127.0.0.1:5001/)**

> ⚠️ **Note:** This project runs on **port 5001** to avoid conflicts with other local projects (e.g., Student Retention System on port 5000).

---

## 📁 Project Architecture Breakdown

- `app.py`: Contains the primary Flask router, PyMongo write controllers, regex lookups, and restful updates.
- `config.py`: Standardizes global settings (folders, size limits, database fallback URIs).
- `static/css/style.css`: Stores the curated design systems, dynamic floating background, glass cards, status badges, and typography configurations.
- `static/js/main.js`: Manages the drag-drop feedback handler, toasts, and Async AJAX dashboard interactions.
- `templates/`: Modular jinja2 HTML components providing flexible page structures.
