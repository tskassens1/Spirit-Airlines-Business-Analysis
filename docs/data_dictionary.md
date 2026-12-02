# Data dictionary

The `Spirit` database (Microsoft SQL Server 2022) combines U.S. Bureau of Transportation Statistics (BTS) on-time flight
records for four airlines — American (AA), Frontier (F9), Allegiant (G4) and Spirit (NK) — with each airline's annual
income statement, balance sheet and cash flow statement.

- **Flights:** January 2021 to May 2026, about 7.7 million rows. The analysis uses 2021–2025 (7,125,544 flights), because 2026
  has no annual financial statements yet.
- **Financial statements:** one row per airline per fiscal year, up to 2011–2025 depending on the airline. Amounts are in USD millions unless noted.

There are 10 tables: one fact table (Flights), five lookup tables, an Airlines bridge table and three financial statement
tables. Times marked *hhmm* are integers on a 24-hour clock (1435 = 2:35 PM).

## Flights (fact table — one row per flight)

| Column | Type | Units | Description | Key / notes |
|---|---|---|---|---|
| Quarter | int | | Quarter of the year (1–4) | FK → Quarter_Key.Code |
| Flight_Date | date | | Date of the flight | PK (part) |
| Airline_ID | varchar(8) | | Carrier code (AA, F9, G4, NK) | PK (part); FK → Airlines.Airline_ID |
| Tail_Num | varchar(15) | | Aircraft tail number | Used to follow each aircraft through its day (R28) |
| Flight_Num | varchar(15) | | Flight number | PK (part); contains some nulls |
| Origin | varchar(8) | | Origin airport code | PK (part); FK → Airport_Key.Code |
| Destination | varchar(8) | | Destination airport code | PK (part); FK → Airport_Key.Code |
| CRS_Departure_Time | int | hhmm | Scheduled departure time | PK (part) |
| Actual_Departure_Time | int | hhmm | Actual departure time | |
| Departure_Delay | int | minutes | Actual minus scheduled departure (early is negative) | |
| Taxi_Out | int | minutes | Taxi-out time | |
| Wheels_Off / Wheels_On | int | hhmm | Wheels-off and wheels-on times | |
| Taxi_In | int | minutes | Taxi-in time | |
| CRS_Arrival_Time / Actual_Arrival_Time | int | hhmm | Scheduled and actual arrival times | |
| Arrival_Delay | int | minutes | Actual minus scheduled arrival (early is negative); NULL for diverted flights | |
| Cancelled | int | | 1 = cancelled | FK → YN_Key.Code |
| Cancellation_Code | varchar(5) | | Reason for cancellation | FK → Cancellation_Key.Code |
| Diverted | int | | 1 = diverted | FK → YN_Key.Code |
| CRS_Elapsed_Time / Actual_Elapsed_Time | int | minutes | Scheduled and actual flight time; actual is NULL for diverted flights | |
| Distance | int | miles | Origin-to-destination distance | |
| Carrier_Delay, Weather_Delay, NAS_Delay, Security_Delay, Late_Aircraft_Delay | int | minutes | Delay minutes by cause | |
| First_Departure_Time | int | hhmm | First gate departure at the origin | |
| Total_Ground_Time_Away_From_Gate / Longest_Ground_Time_Away_From_Gate | int | minutes | Ground time away from the gate for gate returns or cancellations | |
| Diverted_Airport_Landings | varchar(4) | | Number of diversion landings | FK → Diversion_Key.Code |
| Diverted_Flight_Reached_Destination | varchar(5) | | Whether a diverted flight reached its destination | FK → YN_Key.Code |
| Diverted_Time_To_Destination, Diverted_Arrival_Delay | int | minutes | Elapsed time and arrival delay for diverted flights that reached their destination | |
| Diverted_Distance | int | miles | Distance from the scheduled destination to the final diversion airport | |
| Ticker | varchar(10) | | Stock ticker derived from Airline_ID (AA = AAL, F9 = ULCC, G4 = ALGT, NK = SAVE) | FK → Airlines.Ticker |

## Lookup tables

Each lookup table has a `Code` (primary key) and a `Description`.

| Table | Code | Description | Referenced by |
|---|---|---|---|
| Airport_Key | Airport code, e.g. DFW | "City, State: Airport Name" | Flights.Origin, Flights.Destination |
| Quarter_Key | 1–4 | Date range of the quarter | Flights.Quarter |
| Cancellation_Key | Cancellation code | Meaning, e.g. Weather | Flights.Cancellation_Code |
| Diversion_Key | Diversion code | Number of airports landed at, or return to origin | Flights.Diverted_Airport_Landings |
| YN_Key | 0 / 1 | No / Yes | Flights.Cancelled, Flights.Diverted, Flights.Diverted_Flight_Reached_Destination |

## Airlines (bridge table)

| Column | Type | Description | Key |
|---|---|---|---|
| Ticker | varchar(10) | AAL, ALGT, SAVE, ULCC | PK; referenced by Flights and all three financial tables |
| Airline_Name | varchar(100) | Airline name | |
| Airline_ID | varchar(8) | AA, F9, G4, NK | Referenced by Flights.Airline_ID |

## Financial statement tables

`Income_Statement`, `Balance_Sheet` and `Cash_Flow` each have one row per airline per fiscal year, keyed on
`Ticker + Fiscal_Year`. Every other column is a financial line item stored as `decimal(20,6)`, nullable (not every
carrier reports every line), in USD millions unless noted. Lines marked "balancing" are custom-tagged items that make
a statement total; compare their definitions across carriers before adding them up. The exact column names the SQL
uses are listed in [`sql/COLUMN_MAP.md`](../sql/COLUMN_MAP.md).

**Income_Statement (33 line items):** passenger revenue; other/non-ticket revenue; total operating revenues; salaries,
wages and benefits; aircraft fuel; landing fees and other rents; aircraft rent; depreciation and amortization;
maintenance, materials and repairs; distribution/selling and marketing; loss (gain) on disposal of assets; loss on
contract termination; impairment charges; restructuring charges; other operating; special charges (balancing); total
operating expenses; operating income (loss); interest expense; capitalized interest; interest income; loss (gain) on
extinguishment of debt; reorganization items, net; other (income) expense; other items (balancing); total other
(income) expense; income (loss) before taxes; provision (benefit) for income taxes; net income (loss); basic and
diluted EPS (USD per share); basic and diluted weighted-average shares (millions).

**Balance_Sheet (41 line items):**
- **Assets:** cash and equivalents, short-term investments, restricted cash, receivables, prepaid and other current
  assets, total current assets, flight and ground equipment, accumulated depreciation, net property and equipment,
  pre-delivery deposits, operating-lease right-of-use assets, other long-term assets, total assets.
- **Liabilities:** accounts payable, air traffic liability, current maturities of debt and finance leases, current
  operating lease liabilities, other current liabilities, total current liabilities, long-term debt, noncurrent
  operating lease liabilities, deferred taxes, deferred credits, liabilities subject to compromise.
- **Equity:** common stock, additional paid-in capital, treasury stock, retained earnings (accumulated deficit),
  accumulated other comprehensive income, total shareholders' equity (deficit), total liabilities and equity.

**Cash_Flow (40 line items):**
- **Operating:** net income and the adjustments that reconcile it to operating cash flow (depreciation, deferred
  taxes, share-based pay, impairment, working-capital changes such as air traffic liability), ending in net cash from
  operating activities.
- **Investing:** purchases of property and equipment, construction in progress, investment purchases and sales, asset
  sales, ending in net cash from investing activities.
- **Financing:** debt issued and repaid, finance-lease payments, debt costs, equity issued, sale-leaseback proceeds,
  buybacks, ending in net cash from financing activities.
- **Totals:** net change in cash, cash at end of period, interest paid, income taxes paid.

## Relationships

| Child | Parent | Relationship |
|---|---|---|
| Flights.Origin, Flights.Destination | Airport_Key.Code | many-to-one (Airport_Key is used twice) |
| Flights.Quarter | Quarter_Key.Code | many-to-one |
| Flights.Cancellation_Code | Cancellation_Key.Code | many-to-one |
| Flights.Diverted_Airport_Landings | Diversion_Key.Code | many-to-one |
| Flights.Cancelled, .Diverted, .Diverted_Flight_Reached_Destination | YN_Key.Code | many-to-one (YN_Key is used three times) |
| Flights.Airline_ID, Flights.Ticker | Airlines | many-to-one (one airline, many flights) |
| Income_Statement / Balance_Sheet / Cash_Flow .Ticker | Airlines.Ticker | one airline, one row per fiscal year |

The three financial tables match one-to-one on `Ticker + Fiscal_Year`. To link a flight to its airline's results, join on
`Ticker` and `Fiscal_Year = YEAR(Flight_Date)`. **Aggregate flights to airline-year first**; joining raw flights to
yearly financials repeats each revenue figure once per flight.

*Adapted from the team's Part 1 data dictionary (ISA 4060).*
