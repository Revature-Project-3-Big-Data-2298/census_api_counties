import requests
import pandas as pd
import os

API_KEY = "527bee2ef95f18d0fb266fc716130f05db1e5c7a"

output_folder = "census_country_state_county_data"
os.makedirs(output_folder, exist_ok=True)

census_info = {
    2000: {"url": "https://api.census.gov/data/2000/dec/sf1", "var": "P001001"},
    2010: {"url": "https://api.census.gov/data/2010/dec/sf1", "var": "P001001"},
    2020: {"url": "https://api.census.gov/data/2020/dec/pl", "var": "P1_001N"},
}

def fetch_census_data(level, year, info):
    params = {
        "get": f"NAME,{info['var']}",
        "for": f"{level}:*",
        "key": API_KEY
    }
    print(f"📡 Fetching {level}-level Census data for {year}...")

    response = requests.get(info["url"], params=params)
    if response.status_code != 200:
        print(f" Request failed ({response.status_code}): {response.text}")
        return None

    try:
        data = response.json()
        df = pd.DataFrame(data[1:], columns=data[0])
        df.rename(columns={info["var"]: "Total_Population"}, inplace=True)
        df["Total_Population"] = df["Total_Population"].astype(int)
        df["Year"] = year
        df["Level"] = level.capitalize()

        # Add country name
        df["Country"] = "United States"

        # Split state & county names
        if level == "county":
            split_names = df["NAME"].str.split(",", n=1, expand=True)
            df["County"] = split_names[0].str.strip()
            df["State"] = split_names[1].str.strip()
        else:
            df["County"] = ""
            df["State"] = df["NAME"]

        return df
    except Exception as e:
        print(f" JSON Decode Error for {year} ({level}): {e}")
        return None

all_dfs = []

for year, info in census_info.items():
    for level in ["state", "county"]:
        df = fetch_census_data(level, year, info)
        if df is not None:
            file_path = os.path.join(output_folder, f"census_{level}_{year}.csv")
            df.to_csv(file_path, index=False)
            print(f" Saved {year} {level} data to {file_path}")
            all_dfs.append(df)

if all_dfs:
    merged_df = pd.concat(all_dfs, ignore_index=True)
    merged_df = merged_df[["Year", "Level", "Country", "State", "County", "Total_Population"]]
    merged_path = os.path.join(output_folder, "merged_country_state_county_data.csv")
    merged_df.to_csv(merged_path, index=False)
    print(f"\n Merged dataset saved as {merged_path}")
else:
    print("\n No data available to merge.")

print("\n All Census data (country + state + county) downloaded and merged successfully!")
