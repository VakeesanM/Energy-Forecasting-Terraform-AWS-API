import csv
import os
import sys
import requests
from dotenv import load_dotenv
from pathlib import Path
import pandas as pd
from datetime import date, timedelta
import holidays 
import boto3
import sys
load_dotenv()
 
URL = "https://api.eia.gov/v2/electricity/rto/region-sub-ba-data/data/"
DATA_DIR = Path(__file__).resolve().parent / "data"
OUTPUT_FILE = DATA_DIR / "eia930_sce_hourly_demand.csv"
API_KEY = os.getenv("EIA_API_KEY", "DEMO_KEY")

PARAMS = {
    "api_key": API_KEY,
    "frequency": "hourly",
    "data[0]": "value",
    "facets[subba][]": "SCE",
    "sort[0][column]": "period",
    "sort[0][direction]": "desc",
    "offset": 0,
    "length": 5000, 
}
 
 
def fetch_data():
    try:
        response = requests.get(URL, params=PARAMS, timeout=60)
    except requests.RequestException as error:
        # Only the error type is shown, because the full message can include the key
        sys.exit(f"Could not reach the EIA API ({type(error).__name__}).")
 
    if response.status_code == 429:
        sys.exit("Rate limit reached. Wait a while, or set EIA_API_KEY to your own key.")
    if not response.ok:
        sys.exit(f"Request failed: HTTP {response.status_code}\n{response.text[:500]}")
 
    return response.json()["response"]["data"]
 
 
def save_csv(rows, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
 
def get_holidays(years):
    years = [int(y) for y in years]
    days = list(holidays.US(years=years).keys())

    for year in years:
        nov_1 = date(year, 11, 1)
        thanksgiving = nov_1 + timedelta(days=(3 - nov_1.weekday()) % 7 + 21)
        days += [thanksgiving + timedelta(days=1), date(year, 12, 24),date(year, 12, 31)]

    return pd.to_datetime(days)


def process(path):
    data = pd.read_csv(path)
    data.drop(columns=['subba', 'subba-name', 'parent', 'parent-name', 'value-units'], inplace=True)
    data['hour'] = data['period'].str[-2:].astype(int)
    data['date'] = pd.to_datetime(data['period'].str[:-3])
    data['day_name'] = data['date'].dt.day_name()
    
    data['holiday'] = data['date'].isin(get_holidays(data['date'].dt.year.unique())).astype(int)
    data['month'] = data['date'].dt.month
    
    data.drop(columns=['period', 'date'], inplace=True)

    data.to_csv(path, index=False)
    return 


    

def main():
    """
    rows = fetch_data()
    if not rows:
        sys.exit("The API returned no data.")
 
    save_csv(rows, OUTPUT_FILE)
    process(OUTPUT_FILE)
    """
    session = boto3.Session(profile_name="energy")
    s3 = session.client('s3')
    s3.upload_file(
        Filename=OUTPUT_FILE,
        Bucket=sys.argv[1],
        Key='data/hourly_data.csv'
    )

    #print(f"Saved {len(rows)} rows to {OUTPUT_FILE}")
    #print(f"Range: {rows[-1]['period']} to {rows[0]['period']} (UTC)")

if __name__ == "__main__":
    main()
    
 
