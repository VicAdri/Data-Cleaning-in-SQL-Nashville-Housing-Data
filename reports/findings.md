# Nashville Housing Data Cleaning: Findings Report

**Prepared by:** Victor Adrian · **Tools:** SQL Server (T-SQL), Python (pandas) · **Data:** Nashville property sales, 56,477 rows

## 1. Summary

The raw table had four quality problems: 29 sales with no property address, 451 `SoldAsVacant` values coded as Y/N instead of Yes/No, 104 duplicate sales, and address fields that combined street, city and state. The T-SQL script fixes all four; the Python replica confirms every check reaches zero and produces a 56,373-row clean table.

## 2. Data quality checks

| Check | Before | After | Method |
|---|---:|---:|---|
| Rows | 56,477 | 56,373 | – |
| Missing `PropertyAddress` | 29 | 0 | Filled from another sale of the same `ParcelID` |
| `SoldAsVacant` = Y or N | 451 (52 Y, 399 N) | 0 | Mapped to Yes / No |
| Duplicate sales | 104 | 0 | `ROW_NUMBER()` over parcel, address, price, date, legal reference; keep lowest `UniqueID` |
| Distinct property cities after split | – | 14 | – |

Final `SoldAsVacant` split: 51,704 No, 4,669 Yes (8.3% sold vacant).

## 3. Observations on the clean data

| Year | Sales | Median price (all) | Median price (single-family) |
|---|---:|---:|---:|
| 2013 | 11,292 | $180,000 | $185,000 |
| 2014 | 14,274 | $195,000 | $199,000 |
| 2015 | 16,734 | $214,500 | $210,000 |
| 2016 | 14,071 | $229,535 | $235,000 |
| 2019 | 2 | – | – |

- Single-family homes are 60.5% of sales.
- Top cities by sales: Nashville 40,216, Antioch 6,286, Hermitage 3,126, Madison 2,114, Brentwood 1,696.

## 4. Issues found and fixed in the SQL

1. **Wrong target column.** The `OwnerSplitAddress` step ran `SET PropertySplitAddress = PARSENAME(...)`, which overwrote the property street with the owner street and left `OwnerSplitAddress` empty. Corrected to `SET OwnerSplitAddress = ...`.
2. **Leading spaces.** Values after a comma kept a leading space (e.g. `" NASHVILLE"`); `LTRIM` added for city and state.

## 5. Limitations and next steps

- Owner fields and property details (acreage, values, year built, rooms) are missing for 54–55% of rows; they cannot be filled from the data and should be flagged rather than imputed.
- The 2019 records (two rows) look like data-entry outliers and should be confirmed with the source.
- Next step: build a price analysis on the clean table (price per acre by city, effect of vacancy on price).
