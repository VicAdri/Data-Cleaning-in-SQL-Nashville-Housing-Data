# 🏠 Nashville Housing Data Cleaning in SQL

**SQL Server (T-SQL) · Python (replica and checks)**

Turning 56,477 raw property sales records into an analysis-ready table: standard dates, complete addresses split into usable columns, consistent categories and no duplicate sales. The cleaning is written in T-SQL; a Python replica re-runs every step and reports the before/after quality checks.

📜 [Cleaning script (T-SQL)](sql/nashville_housing_cleaning.sql) · 🐍 [Python replica](scripts/clean.py) · 📝 [Full findings report](reports/findings.md)

---

## Goal

Real estate analysts cannot use the raw file as-is: some addresses are missing, address fields mix street, city and state in one column, the `SoldAsVacant` flag uses four different spellings, and some sales are recorded twice. This project fixes each problem with repeatable SQL.

## Results

| Check | Before | After |
|---|---:|---:|
| Rows | 56,477 | 56,373 |
| Missing `PropertyAddress` | 29 | 0 |
| `SoldAsVacant` values | Yes / No / Y / N | Yes / No |
| Duplicate sales (same parcel, address, price, date, legal ref.) | 104 | 0 |
| Address columns | 2 combined | 5 separate (street, city, state) |

![Cleaning impact](images/cleaning_impact.png)

## Cleaning steps

| # | Step | Technique |
|---|---|---|
| 1 | Standardise `SaleDate` to a date | `CONVERT(Date, …)` into a new column |
| 2 | Fill missing property addresses | Self-join on `ParcelID` with `ISNULL` |
| 3 | Split `PropertyAddress` into street and city | `SUBSTRING` + `CHARINDEX` |
| 4 | Split `OwnerAddress` into street, city and state | `PARSENAME` + `REPLACE` |
| 5 | Normalise `SoldAsVacant` | `CASE WHEN 'Y' THEN 'Yes' …` |
| 6 | Remove duplicate sales | CTE with `ROW_NUMBER() OVER (PARTITION BY …)` |
| 7 | Drop replaced columns | `ALTER TABLE … DROP COLUMN` (after stakeholder sign-off) |

## A first look at the clean data

With the data cleaned, basic questions become easy to answer:

- **Sales peaked in 2015** (16,734 recorded sales) and the data effectively covers 2013–2016; only two records are from 2019.
- **Single-family median prices rose every year**, from $185K in 2013 to $235K in 2016 (+27%).
- Nashville itself accounts for 40,216 sales; Antioch (6,286) and Hermitage (3,126) follow.

![Sales by year](images/sales_by_year.png)
![Single-family price](images/single_family_price.png)

## Fixes made in this version

- **Bug fix:** the original script wrote the owner's street into `PropertySplitAddress` instead of `OwnerSplitAddress`, overwriting the property street. It now updates the correct column.
- Split city and state values are trimmed (`LTRIM`) so they no longer start with a space.

## Data

Public Nashville, Tennessee property sales dataset (Kaggle), 56,477 rows × 19 columns, including parcel ID, land use, addresses, sale date and price, legal reference, vacancy flag, owner, acreage, assessed values, year built and rooms. Raw file: [`data/raw/nashville_housing.xlsx`](data/raw/nashville_housing.xlsx). Clean output from the Python replica: [`data/processed/nashville_housing_clean.csv.gz`](data/processed/nashville_housing_clean.csv.gz).

## Repository structure

```
├── sql/                 T-SQL cleaning script
├── data/
│   ├── raw/             Original Excel file
│   └── processed/       Clean output (gzip CSV)
├── images/              Charts used in this README
├── reports/             Findings report and metrics.json
├── scripts/             clean.py (replica + checks) + vizstyle.py
└── requirements.txt
```

## Reproduce

**SQL Server:** import `data/raw/nashville_housing.xlsx` as table `[Nashville Housing]`, then run `sql/nashville_housing_cleaning.sql` section by section.

**Python:**

```bash
pip install -r requirements.txt
python scripts/clean.py
```

---

**Victor Adrian**, Data Analyst · [GitHub](https://github.com/VicAdri)
