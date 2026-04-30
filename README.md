# Field Trip Monitoring System - "Bnot Moshe"
**Developer:** Liora Levi

## Usage Instructions
This system provides real-time geographic monitoring for organized school trips.

### Core Interfaces:
* **Admin Registration:** [http://127.0.0.1:5000/manage_registration](http://127.0.0.1:5000/manage_registration)

Used for onboarding students and teachers into the database prior to the trip.

<img src="registration.png" width="800">

* **Real-Time Map View:** [http://127.0.0.1:5000](http://127.0.0.1:5000)

Monitoring dashboard for teachers and parents.

<img src="t-map.png" width="800">

<img src="p-map.png" width="800">

## API Endpoints (For Tracking Devices):
The system accepts location updates in DMS (Degrees, Minutes, Seconds) format and converts them to decimal coordinates.

* **Teacher Update:** POST [http://127.0.0.1:5000/update_teacher_location](http://127.0.0.1:5000/update_teacher_location)

* **Student Update:** POST [http://127.0.0.1:5000/update_location](http://127.0.0.1:5000/update_location)

### **JSON Payload Format:**

JSON  
{  
  "ID": "500000005",  
  "Coordinates": {  
    "Longitude": {"Degrees": 34, "Minutes": 41, "Seconds": 41},  
    "Latitude": {"Degrees": 32, "Minutes": 4, "Seconds": 25}  
  }  
}  

<img src="json.png" width="800">

## Setup & Installation
The application is built using a Python/Flask backend with SQLite for data persistence.

## Requirements:
* Python 3.10+
* Flask
* Flask-SQLAlchemy

## Installation:
* Install the required packages:

```bash
pip install flask flask-sqlalchemy
```

* Execute the application:
```bash
python app.py
```

The server will automatically launch the Admin Portal in your default browser.

## Technical Assumptions

* **Device Mode:** The tracking device is assumed to have a toggle between "Teacher" and "Student" and sends requests to the correct endpoint based on that selection.

* **Class Association:**  
**Teachers:** Can exist without a classroom (e.g., support staff or chaperones).  
**Students:** Must be assigned to a specific class to allow distance calculations from the responsible teacher.