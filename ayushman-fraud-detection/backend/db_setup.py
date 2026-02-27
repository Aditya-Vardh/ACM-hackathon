import pandas as pd
import mysql.connector
from mysql.connector import errorcode
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from backend.config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DB_PORT

def setup_database():
    print(f"🚀 Connecting to MySQL at {DB_HOST}:{DB_PORT}...")
    
    try:
        # 1. Connect without database to create it
        cnx = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT
        )
        cursor = cnx.cursor()
        
        # 2. Create Database
        try:
            cursor.execute(f"CREATE DATABASE {DB_NAME} DEFAULT CHARACTER SET 'utf8'")
            print(f"✅ Database '{DB_NAME}' created.")
        except mysql.connector.Error as err:
            if err.errno == errorcode.ER_DB_CREATE_EXISTS:
                print(f"ℹ️ Database '{DB_NAME}' already exists.")
            else:
                print(f"❌ Failed creating database: {err}")
                exit(1)
        
        cnx.database = DB_NAME
        
        # 3. Create Table
        TABLES = {}
        TABLES['claims'] = (
            "CREATE TABLE `claims` ("
            "  `hospital_id` varchar(50) NOT NULL,"
            "  `hospital_name` varchar(255) NOT NULL,"
            "  `district` varchar(100) NOT NULL,"
            "  `state` varchar(100) NOT NULL,"
            "  `total_claims` int(11) NOT NULL,"
            "  `avg_claim_amount` float NOT NULL,"
            "  `total_billed` double NOT NULL,"
            "  `readmission_rate` float NOT NULL,"
            "  `procedure_diversity` int(11) NOT NULL,"
            "  `package_upcoding_rate` float NOT NULL,"
            "  `duplicate_claims` int(11) NOT NULL,"
            "  `empanelment_year` int(11) NOT NULL,"
            "  PRIMARY KEY (`hospital_id`)"
            ") ENGINE=InnoDB")

        for table_name in TABLES:
            table_description = TABLES[table_name]
            try:
                print(f"🛠️ Creating table {table_name}: ", end='')
                cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
                cursor.execute(table_description)
            except mysql.connector.Error as err:
                if err.errno == errorcode.ER_TABLE_EXISTS_ERROR:
                    print("already exists.")
                else:
                    print(err.msg)
            else:
                print("OK")

        # 4. Import CSV Data
        csv_path = os.path.join(os.path.dirname(__file__), "..", "data", "claims.csv")
        print(f"📥 Importing data from {csv_path}...")
        df = pd.read_csv(csv_path)
        
        # Fill NaN if any
        df = df.fillna(0)
        
        add_claim = ("INSERT INTO claims "
                     "(hospital_id, hospital_name, district, state, total_claims, avg_claim_amount, total_billed, "
                     "readmission_rate, procedure_diversity, package_upcoding_rate, duplicate_claims, empanelment_year) "
                     "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)")

        for i, row in df.iterrows():
            data_claim = (
                row['hospital_id'], row['hospital_name'], row['district'], row['state'],
                row['total_claims'], row['avg_claim_amount'], row['total_billed'],
                row['readmission_rate'], row['procedure_diversity'], row['package_upcoding_rate'],
                row['duplicate_claims'], row['empanelment_year']
            )
            cursor.execute(add_claim, data_claim)

        cnx.commit()
        print(f"✅ Successfully imported {len(df)} records.")
        
        cursor.close()
        cnx.close()
        
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print("❌ Something is wrong with your user name or password")
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print("❌ Database does not exist")
        else:
            print(f"❌ Error: {err}")

if __name__ == "__main__":
    setup_database()
