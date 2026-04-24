from fastapi import FastAPI
import os
from dotenv import load_dotenv
from pathlib import Path
import requests
import random
import sqlite3
from pydantic import BaseModel

db_connection = sqlite3.connect("weather.db", check_same_thread=False)#creo un archivo llamado weather.db, mi base de datos
                                                                    
db_cursor = db_connection.cursor()#Es la forma de empezar a comunicarme con la BD


#este es  mi modelo para crear mi POST, datos que voy a ingresar desde mi endpoint
class Record(BaseModel):
    city: str
    temperature: float
    humidity: float
    rainfall: float
   

#Creo una tabla sql
db_cursor.execute("""
CREATE TABLE IF NOT EXISTS records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city TEXT,
    temperature REAL,
    humidity REAL,
    rainfall REAL
)
""")

db_cursor.execute("""
CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city TEXT,
    message TEXT
)
""")
db_connection.commit()


env_path = Path(__file__).parent / ".env"
#print("ENV PATH:", env_path) es una prueba para que en mi terminal imprima una ruta
#print("EXISTS:", env_path.exists()) otra prueba muestra true or false

load_dotenv(dotenv_path=env_path)#Carga las variables del archivo .env al entorno de Python  ejemplo API_KEY

app = FastAPI()

API_KEY = os.getenv("API_KEY")
print("API_KEY:", API_KEY) 

@app.get("/")
def root(): 
    return {"message": "API funcionando"}


#---------------------------------------METODOS GET-----------------------------------

@app.get("/weather/{city}")
def get_weather(city: str):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    response = requests.get(url)#hacer una peticion HTTP a internet
    data = response.json() #convierte datos a formato JSON

    return {
    "city": city,
    "temperature": data["main"]["temp"],
    "humidity": data["main"]["humidity"],
    "description": data["weather"][0]["description"]
    }


#-------------**************----------------------
@app.get ("/telemetry")
def telemetry():
    return{
        "temperature": round(random.uniform(10,35),2),
        "humidity": round(random.uniform(30,90),2),
        "pressure": round(random.uniform(900,1100),2),

        #Piranómetro (radiación solar en W/m²)
        "solar_radiation": round(random.uniform(0, 1000), 2),
        
        #Sensor de lluvia (mm/h)
        "rainfall": round(random.uniform(0, 20), 2)


    }


#-------------**************----------------------
@app.get("/full-data/{city}")
def get_full_data(city: str):
    
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    response = requests.get(url) #hacer una peticion HTTP a internet
    weather_data = response.json()#convierte datos a formato JSON


    #Obtenemos data de manera simulada de los sensores con random
    telemetry_data = {
        "temperature": round(random.uniform(10, 35), 2),
        "humidity": round(random.uniform(30, 90), 2),
        "pressure": round(random.uniform(900, 1100), 2),
        "solar_radiation": round(random.uniform(0, 1000), 2),
        "rainfall": round(random.uniform(0, 20), 2)
    }

    alerts = []

    #Creamos este diccionario rules donde se manejaran algunos datos como limite para generar alertas
    rules = [
    {"sensor": "rainfall", "operator": ">", "threshold": 10, "message": "Heavy rain alert"},
    {"sensor": "solar_radiation", "operator": ">", "threshold": 800, "message": "High solar radiation"},
    {"sensor": "temperature", "operator": ">", "threshold": 35, "message": "High temperature warning"},
    {"sensor": "pressure", "operator": "<", "threshold": 950, "message": "Low pressure alert"}
    ]
  #Creamos este loop y condicionales para generar alertas 
    for rule in rules:
        value = telemetry_data[rule["sensor"]]
        threshold = rule["threshold"]
        operator = rule["operator"]

        if (
            (operator == ">" and value > threshold) or
            (operator == "<" and value < threshold) or
            (operator == ">=" and value >= threshold) or
            (operator == "<=" and value <= threshold)
        ):
    
            alerts.append(rule["message"])

            db_cursor.execute("""
            INSERT INTO alerts (city, message)
            VALUES (?, ?)
            """, (city, rule["message"]))

    db_connection.commit()  

    db_cursor.execute("""INSERT INTO records (city, temperature, humidity, rainfall)
    VALUES (?, ?, ?, ?)
    """, (
       city,
       weather_data["main"]["temp"],
       weather_data["main"]["humidity"],
       telemetry_data["rainfall"]
    ))

    db_connection.commit()        
    
         
    return {

     "city": city,
     "weather": {
        "temperature": weather_data["main"]["temp"],
        "humidity": weather_data["main"]["humidity"],
        "description": weather_data["weather"][0]["description"]
    },
    "telemetry": telemetry_data,
    "alerts":alerts
    }


#-------------**************----------------------
@app.get("/records")
def get_records():
    db_cursor.execute("SELECT * FROM records")#“voy a la base de datos y traigo todos los datos de la tabla records que creamos anteriormente”
    rows = db_cursor.fetchall()#trae todos los registros como lista  ejemplo [
                                #(1, "london", 15, 70, 2.3),
                                #(2, "miami", 28, 80, 5.1) ]

    results = []#creamos una lsta vacia

    #recorremos con un loop la lista que hemos creado anteriormente y colocioamos esos datos en resuts
    for row in rows:
        results.append({
            "id": row[0],
            "city": row[1],
            "temperature": row[2],
            "humidity": row[3],
            "rainfall": row[4]
        })

    return results



#-------------**************----------------------
@app.get("/records/humidity/{value}")
def get_records_by_humidity(value: float):
    db_cursor.execute(
        "SELECT * FROM records WHERE humidity > ?",
        (value,)
    )

    rows = db_cursor.fetchall()

    results = []

    for row in rows:
        results.append({
            "id": row[0],
            "city": row[1],
            "temperature": row[2],
            "humidity": row[3],
            "rainfall": row[4]
        })

    return results


#-------------**************----------------------
@app.get("/records-two-parameters")
def get_records(city: str=None, humidity: float=None):
    query = "SELECT * FROM records WHERE 1=1"
    params = []

    if city:
        query += " AND city = ?"
        params.append(city)

    if humidity:
        query += " AND humidity > ?"
        params.append(humidity)

    db_cursor.execute(query, tuple(params)) #siempre esta funcion db_cursos necesita el parametro query o consulta
                                           #y si el paramewtrop viene con ? necesita una tupla o un diccionario
    rows = db_cursor.fetchall()

    result = []

    for row in rows:
        result.append({
            "id": row[0],
            "city": row[1],
            "temperature": row[2],
            "humidity": row[3],
            "rainfall": row[4]
        })

    return result



#-------------**************----------------------
@app.get("/records-Filters") #endpoint con flitros
def get_records(
    city: str = None,
    min_humidity: float = None, #doy ubn valor de minimo valor de humedad
    limit: int = 10,#cantidad de registros que quiero que me traiga
    order_by: str = "id", #Por id quiero que los ordene en caso que la opcion que escriba el usuario no exista
    order: str = "asc" #de manera ascendente en caso que el usuario escriba algo que no exista
):
    query = "SELECT * FROM records WHERE 1=1"
    params = []

    # filtros
    if city:
        query += " AND city = ?"
        params.append(city)

    if min_humidity:
        query += " AND humidity > ?"
        params.append(min_humidity)

    # ⚠️ validación básica (importante)
    allowed_columns = ["id", "city", "temperature", "humidity", "rainfall"]
    if order_by not in allowed_columns: #Por id quiero que los ordene en caso que la opcion que escriba el usuario no exista, para proteger mi base que no se rompa
        order_by = "id"

    if order.lower() not in ["asc", "desc"]:#Por asc quiero que los ordene en caso que la opcion que escriba el usuario no exista, para proteger mi base que no se rompa
        order = "asc"

    # ordenamiento
    query += f" ORDER BY {order_by} {order.upper()}"

    # límite
    query += " LIMIT ?"
    params.append(limit)

    db_cursor.execute(query, tuple(params))
    rows = db_cursor.fetchall()

    results = []

    for row in rows:
        results.append({
            "id": row[0],
            "city": row[1],
            "temperature": row[2],
            "humidity": row[3],
            "rainfall": row[4]
        })

    return results

#-------------**************----------------------
@app.get("/alerts")
def get_alerts():
    db_cursor.execute("SELECT * FROM alerts")
    rows = db_cursor.fetchall()

    results = []

    for row in rows:
        results.append({
            "id": row[0],
            "city": row[1],
            "message": row[2]
        })

    return results   


#-------------**************----------------------
@app.get("/alertsByCity")
def get_alerts(city: str = None):

    query = "SELECT * FROM alerts WHERE 1=1"
    params = []

    if city:
        query += " AND city = ?"
        params.append(city)

    db_cursor.execute(query, tuple(params))
    rows = db_cursor.fetchall()

    results = []

    for row in rows:
        results.append({
            "id": row[0],
            "city": row[1],
            "message": row[2]
        })

    return results


#-------------------------------------METODOS POST-----------------------------------------------------

@app.post("/records")
def create_record(record: Record):

    db_cursor.execute("""
    INSERT INTO records (city, temperature, humidity, rainfall)
    VALUES (?, ?, ?, ?)
    """, (
        record.city,
        record.temperature,
        record.humidity,
        record.rainfall
    ))

    db_connection.commit()

    return {"message": "Record created successfully"}

#-------------------------------------METODOS DELETE-----------------------------------------------------
@app.delete("/records/{record_id}")
def delete_record(record_id: int):

    db_cursor.execute(
        "DELETE FROM records WHERE id = ?",
        (record_id,)
    )

    if db_cursor.rowcount == 0:
        return {"error": "Record not found"}

    db_connection.commit()

    return {"message": f"Record {record_id} deleted"}
    

#-------------------------------------METODOS PUT-----------------------------------------------------
@app.put("/records/{record_id}")
def update_record(record_id: int, record: Record):

    db_cursor.execute("""
    UPDATE records
    SET city = ?, temperature = ?, humidity = ?, rainfall = ?
    WHERE id = ?
    """, (
        record.city,
        record.temperature,
        record.humidity,
        record.rainfall,
        record_id
    ))

    if db_cursor.rowcount == 0:
        return {"error": "Record not found"}

    db_connection.commit()

    return {"message": f"Record {record_id} updated"}

   

