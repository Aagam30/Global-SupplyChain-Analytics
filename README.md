# Global Supply Chain Analytics | SupplyChainX

Analytics engineering project using the Global Superstore dataset to evaluate sales, profit, shipping and inventory-related performance.

Python handles ingestion, data cleaning, feature engineering and KPI generation. The SQL layer provides analytical queries and views. Power BI assets and dashboard previews support reporting.

## Explore

| Dashboard | Preview |
| --- | --- |
| Executive | [Executive dashboard preview](dashboards/screenshots/Executive_Dashboard.png) |
| Sales | [Sales dashboard preview](dashboards/screenshots/Sales_Dashboard.png) |
| Inventory | [Inventory dashboard preview](dashboards/screenshots/Inventory_Dashboard.png) |
| Shipping | [Shipping dashboard preview](dashboards/screenshots/Shipping_Dashboard.png) |

![Executive dashboard preview](dashboards/screenshots/Executive_Dashboard.png)

- [Business insights](reports/business_insights_report.md) · [KPI results](reports/kpis.csv)
- [SQL analytics](sql/analytics_queries.sql) · [Power BI data model](powerbi/data_model.md)
- [Full technical guide](TECHNICAL_GUIDE.md)

## Run locally

```bash
python -m pip install -r requirements.txt
python python/main.py
python -m pytest
```

The pipeline refreshes processed datasets and reports. View the [exploratory notebook](notebooks/exploratory_analysis.ipynb) for further analysis.

[Portfolio](https://aagamportfolio.vercel.app/) · [MIT License](LICENSE)
