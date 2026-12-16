"""Python replica of sql/nashville_housing_cleaning.sql with before/after checks.

Run from the repo root:  python scripts/clean.py
Outputs: data/processed/nashville_housing_clean.csv.gz, reports/metrics.json, images/*.png
"""
import json
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

import vizstyle as vs

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "images"
IMG.mkdir(exist_ok=True)

df = pd.read_excel(ROOT / "data" / "raw" / "nashville_housing.xlsx")
df.columns = df.columns.str.strip()          # "UniqueID " -> "UniqueID"
before = {
    "rows": len(df),
    "null_property_address": int(df.PropertyAddress.isna().sum()),
    "sold_as_vacant_values": df.SoldAsVacant.value_counts().to_dict(),
    "sold_as_vacant_Y_or_N": int(df.SoldAsVacant.isin(["Y", "N"]).sum()),
}
key = ["ParcelID", "PropertyAddress", "SalePrice", "SaleDate", "LegalReference"]

# 1. Date only
df["SaleDate"] = pd.to_datetime(df.SaleDate).dt.date

# 2. Fill PropertyAddress from another sale of the same parcel
lookup = (df.dropna(subset=["PropertyAddress"]).drop_duplicates("ParcelID")
            .set_index("ParcelID").PropertyAddress)
missing = df.PropertyAddress.isna()
df.loc[missing, "PropertyAddress"] = df.loc[missing, "ParcelID"].map(lookup)
filled = int(missing.sum() - df.PropertyAddress.isna().sum())

# 3. Split PropertyAddress
parts = df.PropertyAddress.str.split(",", n=1, expand=True)
df["PropertySplitAddress"] = parts[0].str.strip()
df["PropertySplitCity"] = parts[1].str.strip()

# 4. Split OwnerAddress (street, city, state)
o = df.OwnerAddress.str.rsplit(",", n=2, expand=True)
df["OwnerSplitAddress"], df["OwnerSplitCity"], df["OwnerSplitState"] = (
    o[0].str.strip(), o[1].str.strip(), o[2].str.strip())

# 5. Y/N -> Yes/No
df["SoldAsVacant"] = df.SoldAsVacant.replace({"Y": "Yes", "N": "No"})

# 6. Remove duplicates (keep lowest UniqueID, as ROW_NUMBER ... ORDER BY UniqueID)
df = df.sort_values("UniqueID").drop_duplicates(subset=key, keep="first")

after = {
    "rows": len(df),
    "null_property_address": int(df.PropertyAddress.isna().sum()),
    "sold_as_vacant_values": df.SoldAsVacant.value_counts().to_dict(),
    "duplicate_rows": int(df.duplicated(subset=key).sum()),
    "duplicate_rows_removed": before["rows"] - len(df),
    "property_addresses_filled": filled,
    "property_cities": int(df.PropertySplitCity.nunique()),
}

# 7. Drop columns replaced by the split versions
clean = df.drop(columns=["OwnerAddress", "TaxDistrict", "PropertyAddress"])
(ROOT / "data" / "processed").mkdir(parents=True, exist_ok=True)
clean.to_csv(ROOT / "data" / "processed" / "nashville_housing_clean.csv.gz",
             index=False, compression="gzip")

# Exploration on the clean data
d = clean.copy()
d["year"] = pd.to_datetime(d.SaleDate).dt.year
by_year = d.groupby("year").agg(sales=("UniqueID", "size"), median_price=("SalePrice", "median"))
sf = d[d.LandUse.eq("SINGLE FAMILY")].groupby("year").SalePrice.median()
city = d.PropertySplitCity.value_counts().head(8)
m = {"before": before, "after": after,
     "sales_by_year": by_year.sales.to_dict(),
     "median_price_by_year": by_year.median_price.to_dict(),
     "median_single_family_price_by_year": sf.to_dict(),
     "top_cities": city.to_dict(),
     "single_family_share_pct": round(d.LandUse.eq("SINGLE FAMILY").mean() * 100, 1),
     "sold_as_vacant_yes_pct": round(d.SoldAsVacant.eq("Yes").mean() * 100, 1)}
(ROOT / "reports").mkdir(exist_ok=True)
(ROOT / "reports" / "metrics.json").write_text(json.dumps(m, indent=2, default=str))

# Chart 1: what the cleaning fixed
issues = ["Missing property\naddresses", "Y/N values in\nSoldAsVacant", "Duplicate sales"]
fig, ax = plt.subplots(figsize=(8.5, 3.6))
vals = [before["null_property_address"], before["sold_as_vacant_Y_or_N"], after["duplicate_rows_removed"]]
vs.vbar(ax, issues, vals, title="Data quality issues fixed by the cleaning script",
        sub="Rows affected before cleaning; all three reach zero after")
vs.save(fig, IMG / "cleaning_impact.png")

# Chart 2: sales per year (2019 is partial)
fig, ax = plt.subplots(figsize=(8.5, 3.8))
main = by_year[by_year.index <= 2016]
yrs = [str(y) for y in main.index]
vs.vbar(ax, yrs, list(main.sales.values), highlight={yrs[int(main.sales.values.argmax())]},
        title="Sales peaked in 2015", sub="Recorded sales per year, clean data, 2013–2016",
        yfmt=vs.thousands)
vs.save(fig, IMG / "sales_by_year.png")

# Chart 3: median single-family price, 2013-2016
sf_main = sf[sf.index <= 2016]
fig, ax = plt.subplots(figsize=(8.5, 3.8))
ax.plot([str(y) for y in sf_main.index], sf_main.values, color=vs.ACCENT, marker="o", markersize=6)
for i, v in enumerate(sf_main.values):
    ax.annotate(f"${v/1e3:,.0f}K", (i, v), textcoords="offset points", xytext=(0, 9),
                ha="center", fontsize=9)
ax.set_ylim(0, sf_main.max() * 1.2)
ax.yaxis.set_major_formatter(plt.FuncFormatter(vs.money))
ax.grid(axis="x", visible=False)
ax.set_title("Single-family median sale price climbed every year")
vs.subtitle(ax, "Median sale price, single-family homes, 2013–2016")
vs.save(fig, IMG / "single_family_price.png")
print(json.dumps(m, indent=1, default=str))
