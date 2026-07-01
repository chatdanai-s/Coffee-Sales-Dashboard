# Vending Machine Sales Dashboard

A single-screen business intelligence dashboard built with Streamlit and Plotly, analysing 13 months of vending machine transaction data across revenue, product performance, and customer loyalty.

![Dashboard Preview](images/dashboard.jpg)

---

## Run it

Double-click `run_dashboard.bat`, or view the [live deployment here](https://chatdanai-s-coffee-sales-dashboard.streamlit.app/) (in light mode).

---

## Key results

- Latte, Americano with Milk, and Cappuccino together accounted for 62% of total revenue, with the remaining five products splitting the other 38%.
- Transactions consistently peaked around 10:00, and weekdays averaged 19% more revenue per day than weekends.
- Hot Chocolate and Cocoa saw a 2-3x jump in monthly revenue share from Q4 2024 to Q1 2025, corresponding to winter, pointing to clear seasonal demand that could inform restocking schedules.
- Customers with 5 or more visits made up 9.2% of the customer base but drove 47.4% of total revenue. **Protecting this segment is the single highest-leverage action available to the business.**

---

## What it covers

**Revenue & Growth** -- weekly or monthly revenue and order counts, with a linear trend line showing whether the business is growing or declining.

**Time Patterns** -- three views: hourly (when does the machine peak?), weekday (which days drive the most revenue?), and quarterly (Q2 2024 through Q1 2025). Q1 2024 is excluded as it represents an incomplete quarter.

**Product Performance** -- a ranked bar chart of all eight products by total revenue, plus a monthly share heatmap showing which products spike in certain months and fade in others.

**Customer Intelligence** -- three views that share the same "regular customer" threshold set by the slider:
- Top 15 customer IDs by lifetime revenue
- Monthly revenue stacked by regular vs one-time customers
- Average monthly spend per regular customer over time, with a trend line

**Regular vs One-Time Revenue Split** -- a donut chart breaking down how much revenue comes from loyal customers versus one-time or rare visitors, with the threshold adjustable live.

**Management Focus** -- three metric cards at the bottom summarising overall revenue direction, whether regulars are spending more or less, and what share of total revenue loyal customers represent.

---

## Dataset

| Field | Description |
|---|---|
| `datetime` | Timestamp of transaction |
| `cash_type` | Payment method (card or cash) |
| `card` | Anonymised customer ID |
| `money` | Transaction value in Ukrainian Hryvnia (₴) |
| `coffee_name` | Product purchased |

3,636 transactions across 1,316 unique customers, March 2024 to March 2025.

Source: Purchases made using a coffee machine installed in a shopping center in Vinnytsia, Ukraine. Via [Kaggle -- Coffee Sales](https://www.kaggle.com/datasets/ihelon/coffee-sales/data).

---

## Design decisions

The "regular customer" definition is not hardcoded. The slider lets you set the visit threshold, and every section that references customer segments updates simultaneously -- the stacked revenue chart, the spend trend, and the donut all reflect the same value.

Q1 2024 is excluded from the quarterly view because the dataset starts mid-quarter. Including it would make Q1 look artificially weak and distort any quarter-on-quarter comparison.

The monthly fads heatmap normalises within each month rather than across the full period, so you can see which product dominated that month regardless of absolute revenue. This surfaces seasonal shifts that would otherwise be hidden behind a consistently top-selling product.

---

## Stack

- [Streamlit](https://streamlit.io) -- dashboard framework
- [Plotly](https://plotly.com/python) -- interactive charts
- [pandas](https://pandas.pydata.org) -- data wrangling
- [NumPy](https://numpy.org) -- trend line computation
