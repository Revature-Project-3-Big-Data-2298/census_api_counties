import pandas as pd
import os
import matplotlib.pyplot as plt

# ==========================
# LOAD CLEAN DATA
# ==========================
data_folder = os.path.join(os.path.dirname(__file__), "census_country_state_county_data")
results_folder = os.path.join(data_folder, "analysis_results")
os.makedirs(results_folder, exist_ok=True)

state_df = pd.read_csv(os.path.join(data_folder, "state_population_full.csv"))
region_df = pd.read_csv(os.path.join(data_folder, "region_population_by_year.csv"))
county_df = pd.read_csv(os.path.join(data_folder, "county_population_full.csv"))

# ==========================
# 1. TOTAL POPULATION (U.S.)
# ==========================
total_us_pop = state_df.groupby("Year")["Total_Population"].sum().reset_index()
total_us_pop.to_csv(os.path.join(results_folder, "total_us_population.csv"), index=False)
print("\n1️⃣ Total population of all US states/territories:")
print(total_us_pop)

# ==========================
# 2. REGION WITH HIGHEST POPULATION EACH YEAR
# ==========================
region_max = region_df.loc[region_df.groupby("Year")["Total_Population"].idxmax()]
region_max.to_csv(os.path.join(results_folder, "highest_region_by_year.csv"), index=False)
print("\n2️⃣ Region with highest population each year:")
print(region_max)

# ==========================
# 3. POPULATION COMPARISON ACROSS YEARS
# ==========================
state_rank = (
    state_df[state_df["Year"].isin([2000, 2010, 2020])]
    .sort_values(["Year", "Total_Population"], ascending=[True, False])
)
state_rank.to_csv(os.path.join(results_folder, "state_ranking_by_year.csv"), index=False)
print("\n3️⃣ State ranking by population (2000–2020):")
print(state_rank.head(10))

# ==========================
# 4. STATE GROWTH (TOTAL + PERCENT)
# ==========================
state_growth = (
    state_df.pivot(index="State", columns="Year", values="Total_Population")
    .reset_index()
)
state_growth["Total_Increase"] = state_growth[2020] - state_growth[2000]
state_growth["Percent_Increase"] = (state_growth["Total_Increase"] / state_growth[2000]) * 100
state_growth = state_growth.sort_values("Percent_Increase", ascending=False)
state_growth.to_csv(os.path.join(results_folder, "state_growth_2000_2020.csv"), index=False)
print("\n4️⃣ Fastest-growing states (2000–2020):")
print(state_growth.head(10))

# ==========================
# 5. REGION GROWTH (TOTAL + PERCENT)
# ==========================
region_growth = region_df.pivot(index="Region", columns="Year", values="Total_Population").reset_index()
region_growth["Total_Increase"] = region_growth[2020] - region_growth[2000]
region_growth["Percent_Increase"] = (region_growth["Total_Increase"] / region_growth[2000]) * 100
region_growth = region_growth.sort_values("Percent_Increase", ascending=False)
region_growth.to_csv(os.path.join(results_folder, "region_growth_2000_2020.csv"), index=False)
print("\n5️⃣ Region growth (2000–2020):")
print(region_growth)

# ==========================
# 6. STATES WITH DECREASING POPULATION
# ==========================
state_decline = state_growth[state_growth["Total_Increase"] < 0]
state_decline.to_csv(os.path.join(results_folder, "states_with_decline.csv"), index=False)
print("\n6️⃣ States decreasing in population:")
print(state_decline)

# ==========================
# 7. VISUALIZATIONS
# ==========================
# --- US Total Population Trend ---
plt.figure(figsize=(7,4))
plt.plot(total_us_pop["Year"], total_us_pop["Total_Population"], marker='o')
plt.title("Total U.S. Population (2000–2020)")
plt.xlabel("Year")
plt.ylabel("Population")
plt.grid(True)
plt.savefig(os.path.join(results_folder, "us_total_population_trend.png"), bbox_inches="tight")

# --- Region Growth Trend ---
plt.figure(figsize=(8,5))
for region in region_df["Region"].unique():
    sub = region_df[region_df["Region"] == region]
    plt.plot(sub["Year"], sub["Total_Population"], marker='o', label=region)
plt.legend()
plt.title("Regional Population Growth (2000–2020)")
plt.xlabel("Year")
plt.ylabel("Population")
plt.grid(True)
plt.savefig(os.path.join(results_folder, "region_growth_trend.png"), bbox_inches="tight")

# --- Top 10 Fastest Growing States ---
plt.figure(figsize=(9,5))
top10 = state_growth.head(10)
plt.bar(top10["State"], top10["Percent_Increase"], color='teal')
plt.title("Top 10 Fastest Growing States (2000–2020)")
plt.xticks(rotation=45, ha='right')
plt.ylabel("Percent Increase")
plt.tight_layout()
plt.savefig(os.path.join(results_folder, "top10_fastest_growing_states.png"), bbox_inches="tight")

print("\n7️⃣ Visualization files saved under:", results_folder)

# ==========================
# 8. OTHER TRENDS (Simple Insight)
# ==========================
print("\n8️⃣ Observation: Southern and Western regions dominate population growth, "
      "while Midwest and Northeast grow slower or decline in some states.")

# ==========================
# 9. PREDICT 2030 POPULATION
# ==========================
growth_rate = (total_us_pop.loc[total_us_pop["Year"] == 2020, "Total_Population"].values[0] -
               total_us_pop.loc[total_us_pop["Year"] == 2000, "Total_Population"].values[0]) / 20
pred_2030 = total_us_pop.loc[total_us_pop["Year"] == 2020, "Total_Population"].values[0] + growth_rate * 10
print(f"\n9️⃣ Estimated U.S. Population in 2030 (linear growth): {pred_2030:,.0f}")

# Example state prediction for Texas and California
for state in ["Texas", "California"]:
    row = state_growth[state_growth["State"] == state]
    est2030 = row[2020].values[0] + (row["Total_Increase"].values[0] / 2)
    print(f"   {state}: predicted ≈ {est2030:,.0f}")

# ==========================
# 10. COUNTY GROWTH
# ==========================
county_growth = (
    county_df.pivot_table(index=["State","County"], columns="Year", values="Total_Population")
    .reset_index()
)
county_growth["Total_Increase"] = county_growth[2020] - county_growth[2000]
county_growth["Percent_Increase"] = (county_growth["Total_Increase"] / county_growth[2000]) * 100
county_growth = county_growth.sort_values("Percent_Increase", ascending=False)
county_growth.to_csv(os.path.join(results_folder, "county_growth_2000_2020.csv"), index=False)
print("\n🔟 Top 10 fastest-growing counties:")
print(county_growth.head(10))

print("\n🏁 Analysis complete! All results saved in:", results_folder)
