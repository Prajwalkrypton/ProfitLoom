import sqlite3
import time
import random
import os
from datetime import datetime
import pandas as pd

DB_PATH = os.path.join(os.path.dirname(__file__), 'app', 'data', 'sensor_telemetry.db')
ANOMALY_FLAG_PATH = os.path.join(os.path.dirname(__file__), 'anomaly.flag')

MACHINES = ["CNC_1", "CNC_2", "CNC_3", "CNC_4", "CNC_5", "CNC_6", "CNC_7"]

def setup_database():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create the telemetry table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS telemetry (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        machine_id TEXT,
        vibration REAL,
        temperature REAL,
        current REAL,
        pressure REAL,
        operating_hours REAL
    )
    ''')
    
    # Check if table is empty, if so, seed it with the original static data
    cursor.execute('SELECT COUNT(*) FROM telemetry')
    if cursor.fetchone()[0] == 0:
        seed_csv = os.path.join(os.path.dirname(__file__), 'synthetic-data', 'synthetic_sensor_data.csv')
        if os.path.exists(seed_csv):
            print("Seeding database with historical data...")
            df = pd.read_csv(seed_csv)
            df.to_sql('telemetry', conn, if_exists='append', index=False)
            
    conn.commit()
    conn.close()

def generate_reading(machine_id, base_hours, is_anomaly=False):
    """Generates a realistic sensor reading."""
    reading = {
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'machine_id': machine_id,
        'vibration': max(0.1, random.gauss(1.2, 0.2)),
        'temperature': max(20.0, random.gauss(65.0, 3.0)),
        'current': max(5.0, random.gauss(12.0, 0.8)),
        'pressure': max(0.5, random.gauss(2.1, 0.1)),
        'operating_hours': base_hours + (random.random() * 0.1) # Slowly increment
    }
    
    # Inject anomaly into CNC_1 if flag is present
    if is_anomaly and machine_id == "CNC_1":
        reading['vibration'] += random.uniform(1.0, 1.5)  # Spike vibration
        reading['temperature'] += random.uniform(15.0, 25.0) # Spike heat
        reading['current'] += random.uniform(2.0, 5.0) # Spike current
        
    return reading

def run_simulator():
    print("=== ProfitLoom Live IoT Simulator Started ===")
    print(f"Writing to Database: {DB_PATH}")
    print(f"To trigger an anomaly, create a file named '{os.path.basename(ANOMALY_FLAG_PATH)}' in this directory.")
    
    setup_database()
    
    # Track base operating hours
    operating_hours = {m: random.uniform(800, 1500) for m in MACHINES}
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        while True:
            is_anomaly = os.path.exists(ANOMALY_FLAG_PATH)
            if is_anomaly:
                print("⚠️ ANOMALY DETECTED! Injecting failure signature into CNC_1...")
                
            for machine_id in MACHINES:
                reading = generate_reading(machine_id, operating_hours[machine_id], is_anomaly)
                operating_hours[machine_id] = reading['operating_hours']
                
                cursor.execute('''
                INSERT INTO telemetry (timestamp, machine_id, vibration, temperature, current, pressure, operating_hours)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    reading['timestamp'], reading['machine_id'], reading['vibration'], 
                    reading['temperature'], reading['current'], reading['pressure'], 
                    reading['operating_hours']
                ))
            
            conn.commit()
            
            # Prune old records to keep DB fast (keep last 1000)
            cursor.execute('''
            DELETE FROM telemetry WHERE id NOT IN (
                SELECT id FROM telemetry ORDER BY id DESC LIMIT 1000
            )
            ''')
            conn.commit()
            
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Wrote live telemetry for 7 machines.")
            time.sleep(3)  # Send new telemetry every 3 seconds
            
    except KeyboardInterrupt:
        print("\nSimulator stopped by user.")
    finally:
        conn.close()

if __name__ == "__main__":
    run_simulator()
