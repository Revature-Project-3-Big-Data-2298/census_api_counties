import requests
import pandas as pd
import os

# ==========================
# CONFIGURATION
# ==========================
API_KEY = "527bee2ef95f18d0fb266fc716130f05db1e5c7a"

# Always create output folder inside this script’s directory
output_folder = os.path.join(os.path.dirname(__file__), "census_country_state_county_data")
os.makedirs(output_folder, exist_ok=True)

# Census endpoints for each decade
census_info = {
    2000: {"url": "https://api.census.gov/data/2000/dec/sf1", "var": "P001001"},
    2010: {"url": "https://api.census.gov/data/2010/dec/sf1", "var": "P001001"},
    2020: {"url": "https://api.census.gov/data/2020/dec/pl", "var": "P1_001N"},
}

# U.S. Census regions
regions = {
    "Northeast": [
        "Connecticut","Maine","Massachusetts","New Hampshire","Rhode Island","Vermont",
        "New Jersey","New York","Pennsylvania"
    ],
    "Midwest": [
        "Illinois","Indiana","Michigan","Ohio","Wisconsin",
        "Iowa","Kansas","Minnesota","Missouri","Nebraska",
        "North Dakota","South Dakota"
    ],
    "South": [
        "Delaware","District of Columbia","Florida","Georgia","Maryland",
        "North Carolina","South Carolina","Virginia","West Virginia",
        "Alabama","Kentucky","Mississippi","Tennessee",
        "Arkansas","Louisiana","Oklahoma","Texas"
    ],
    "West": [
        "Arizona","Colorado","Idaho","Montana","Nevada","New Mexico","Utah","Wyoming",
        "Alaska","California","Hawaii","Oregon","Washington"
    ]
}

# ==========================
# FETCH FUNCTION
# ==========================
def fetch_census_data(level, year, info):
    """Fetch Census data for 'state' or 'county'."""
    params = {
        "get": f"NAME,{info['var']}",
        "for": f"{level}:*",
        "key": API_KEY
    }
    print(f"📡 Fetching {level}-level Census data for {year}...")

    response = requests.get(info["url"], params=params)
    if response.status_code != 200:
        print(f"❌ Request failed ({response.status_code}): {response.text}")
        return None

    try:
        data = response.json()
        df = pd.DataFrame(data[1:], columns=data[0])
        df.rename(columns={info["var"]: "Total_Population"}, inplace=True)
        df["Total_Population"] = df["Total_Population"].astype(int)
        df["Year"] = year
        df["Level"] = level.capitalize()
        df["Country"] = "United States"

        # Split state/county name
        if level == "county":
            split_names = df["NAME"].str.split(",", n=1, expand=True)
            df["County"] = split_names[0].str.strip()
            df["State"] = split_names[1].str.strip()
        else:
            df["County"] = ""
            df["State"] = df["NAME"]

        return df
    except Exception as e:
        print(f"⚠️ JSON Decode Error for {year} ({level}): {e}")
        return None

# ==========================
# MAIN FETCH LOOP
# ==========================
all_dfs = []
state_all = []
county_all = []

for year, info in census_info.items():
    # ---- State ----
    state_df = fetch_census_data("state", year, info)
    if state_df is not None:
        state_all.append(state_df)
        all_dfs.append(state_df)
        print(f"✅ {year} state data fetched successfully.")

    # ---- County ----
    county_df = fetch_census_data("county", year, info)
    if county_df is not None:
        county_all.append(county_df)
        all_dfs.append(county_df)
        print(f"✅ {year} county data fetched successfully.")

# ==========================
# SAVE CLEAN STATE & COUNTY FILES BEFORE MERGE
# ==========================
if state_all:
    state_full = pd.concat(state_all, ignore_index=True)
    state_full = state_full[["Year", "Level", "State", "Total_Population"]]
    state_full = state_full.sort_values(["Year", "State"])
    state_full_path = os.path.join(output_folder, "state_population_full.csv")
    state_full.to_csv(state_full_path, index=False)
    print(f"✅ Clean state dataset saved to {state_full_path}")

if county_all:
    county_full = pd.concat(county_all, ignore_index=True)
    county_full = county_full[["Year", "Level", "State", "County", "Total_Population"]]
    county_full = county_full.sort_values(["Year", "State", "County"])
    county_full_path = os.path.join(output_folder, "county_population_full.csv")
    county_full.to_csv(county_full_path, index=False)
    print(f"✅ Clean county dataset saved to {county_full_path}")

# ==========================
# MERGE STATE + COUNTY INTO ONE CLEAN FILE
# ==========================
if all_dfs:
    merged_df = pd.concat(all_dfs, ignore_index=True)
    merged_df = merged_df[["Year", "Level", "State", "County", "Total_Population"]]
    merged_path = os.path.join(output_folder, "merged_country_state_county_data.csv")
    merged_df.to_csv(merged_path, index=False)
    print(f"\n✅ Combined dataset saved as {merged_path}")
else:
    print("\n⚠️ No data available to merge.")
    exit()

# ==========================
# ADD REGION + SUMMARY TABLES
# ==========================
def find_region(state_name):
    for region, states in regions.items():
        if state_name in states:
            return region
    return "Other"

state_df = merged_df[merged_df["Level"] == "State"].copy()
state_df["Region"] = state_df["State"].apply(find_region)
state_df = state_df[state_df["Region"] != "Other"]

# --- State by year ---
state_summary = (
    state_df[["Year", "State", "Region", "Total_Population"]]
    .sort_values(["Region", "State", "Year"])
    .reset_index(drop=True)
)
state_summary_path = os.path.join(output_folder, "state_population_by_year.csv")
state_summary.to_csv(state_summary_path, index=False)
print(f"✅ State summary saved to {state_summary_path}")

# --- Country by year ---
country_summary = (
    state_df.groupby("Year", as_index=False)["Total_Population"].sum()
    .assign(Country="United States")
)
country_summary_path = os.path.join(output_folder, "country_population_by_year.csv")
country_summary.to_csv(country_summary_path, index=False)
print(f"✅ Country summary saved to {country_summary_path}")

# --- Region by year ---
region_summary = (
    state_df.groupby(["Year", "Region"], as_index=False)["Total_Population"].sum()
)
region_summary_path = os.path.join(output_folder, "region_population_by_year.csv")
region_summary.to_csv(region_summary_path, index=False)
print(f"✅ Region summary saved to {region_summary_path}")

# ==========================
# DONE
# ==========================
print("\n🏁 All Census data successfully fetched, cleaned, and summarized!")
