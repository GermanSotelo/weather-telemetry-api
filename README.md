# Weather Telemetry API

# Description

Backend API built with FastAPI that combines real-time weather data with simulated telemetry (rainfall, temperature, solar radiation) to generate intelligent alerts.
Designed to support agricultural decision-making.

---

# Architecture Overview

* FastAPI REST API
* External API integration (OpenWeather)
* JSON data processing
* Simulated telemetry system
* Rule-based alert generation
* SQLite database (records & alerts)
* Dynamic filtering (city, humidity)
* Sorting and pagination

---

# Technologies

* Python
* FastAPI
* SQLite
* Pydantic
* Requests

---

#Main Endpoints

#Weather + Telemetry

* `GET /full-data/{city}` → Get weather + telemetry + alerts

#Records

* `GET /records` → List records (filters supported)
* `POST /records` → Create record
* `PUT /records/{id}` → Update record
* `DELETE /records/{id}` → Delete record

#Alerts

* `GET /alerts` → List alerts
* `GET /alerts?city=...` → Filter alerts by city

---

#How to Run

```bash
uvicorn main:app --reload
```

Then open:

```
http://127.0.0.1:8000/docs
```

---

#Key Features

* Dynamic SQL queries with safe parameters
* Alert system based on sensor thresholds
* Persistent storage with SQLite
* Full CRUD operations
* Clean API structure

---

#Author

German Sotelo
