import os
import json
from app import app, db
import models
from utils import migrate_json_to_db, DATA_FILE

with app.app_context():
    print("Clearing database...")
    db.drop_all()
    db.create_all()
    
    if os.path.exists(DATA_FILE):
        print(f"Loading data from {DATA_FILE}...")
        with open(DATA_FILE, 'r') as f:
            json_data = json.load(f)
            migrate_json_to_db(json_data, db, models)
        print("Seeding complete.")
    else:
        print("data.json not found!")
