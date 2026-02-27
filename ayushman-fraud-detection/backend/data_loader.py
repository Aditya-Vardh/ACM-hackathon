import pandas as pd
import os
from sqlalchemy import create_engine
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
try:
    from backend.config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DB_PORT
    DB_STATUS = "Configured"
except ImportError:
    DB_STATUS = "Not Configured"

DISTRICT_COORDS = {
    "Nagpur":              (21.1458, 79.0882),
    "Lucknow":             (26.8467, 80.9462),
    "Jaipur":              (26.9124, 75.7873),
    "Patna":               (25.5941, 85.1376),
    "Chennai":             (13.0827, 80.2707),
    "Bhopal":              (23.2599, 77.4126),
    "Bhubaneswar":         (20.2961, 85.8245),
    "Ahmedabad":           (23.0225, 72.5714),
    "Ranchi":              (23.3441, 85.3096),
    "Delhi":               (28.7041, 77.1025),
    "Coimbatore":          (11.0168, 76.9558),
    "Kolkata":             (22.5726, 88.3639),
    "Varanasi":            (25.3176, 82.9739),
    "Bengaluru":           (12.9716, 77.5946),
    "Hyderabad":           (17.3850, 78.4867),
    "Indore":              (22.7196, 75.8577),
    "Thiruvananthapuram":  (8.5241, 76.9366),
    "Pune":                (18.5204, 73.8567),
    "Agra":                (27.1767, 78.0081),
    "Srinagar":            (34.0837, 74.7973),
    "Jabalpur":            (23.1815, 79.9864),
    "Tirupati":            (13.6288, 79.4192),
    "Guwahati":            (26.1445, 91.7362),
    "Dehradun":            (30.3165, 78.0322),
    "Raipur":              (21.2514, 81.6296),
    "Mysuru":              (12.2958, 76.6394),
    "Surat":               (21.1702, 72.8311),
    "Sikar":               (27.6094, 75.1399),
    "Vizag":               (17.6868, 83.2185),
    "Kanpur":              (26.4499, 80.3319),
    "Nashik":              (19.9975, 73.7898),
    "Kochi":               (9.9312, 76.2673),
    "Madurai":             (9.9252, 78.1198),
    "Dhanbad":             (23.7957, 86.4304),
    "Aurangabad":          (19.8762, 75.3433),
    "Ludhiana":            (30.9010, 75.8573),
    "Imphal":              (24.8170, 93.9368),
    "Jodhpur":             (26.2389, 73.0243),
    "Health City":         (17.3850, 78.4867), # Default
}

def load_claims(filepath=None, use_db=True):
    
    df = None
    
    if use_db and DB_STATUS == "Configured":
        try:
            engine = create_engine(f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}")
            df = pd.read_sql("SELECT * FROM claims", engine)
            print(f"[DataLoader] Successfully loaded {len(df)} records from MySQL database.")
        except Exception as e:
            print(f"[DataLoader] MySQL connection failed: {e}. Falling back to CSV.")
            df = None

    if df is None:
        if filepath is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            filepath = os.path.join(base_dir, "..", "data", "claims.csv")
        
        if os.path.exists(filepath):
            df = pd.read_csv(filepath)
            print(f"[DataLoader] Loaded {len(df)} records from CSV: '{filepath}'")
        else:
            print(f"[DataLoader] CRITICAL: File not found at {filepath}")
            return pd.DataFrame()

    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str).str.strip()

    df["latitude"]  = df["district"].map(lambda d: DISTRICT_COORDS.get(d, (22.5, 80.0))[0])
    df["longitude"] = df["district"].map(lambda d: DISTRICT_COORDS.get(d, (22.5, 80.0))[1])

    return df
