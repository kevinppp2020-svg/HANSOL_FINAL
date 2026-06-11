import json
import os
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
COMPANIES_FILE = os.path.join(DATA_DIR, "companies.json")
FINANCIALS_FILE = os.path.join(DATA_DIR, "financials.json")


def load_companies() -> list:
    if not os.path.exists(COMPANIES_FILE):
        return []
    with open(COMPANIES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_companies(companies: list):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(COMPANIES_FILE, "w", encoding="utf-8") as f:
        json.dump(companies, f, ensure_ascii=False, indent=2)


def load_financials() -> dict:
    if not os.path.exists(FINANCIALS_FILE):
        return {}
    with open(FINANCIALS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_financials(data: dict):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(FINANCIALS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_summary_df(year: str) -> pd.DataFrame:
    financials = load_financials()
    rows = []
    for corp_code, years in financials.items():
        if year in years:
            rows.append(years[year])
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows)


def get_company_history(corp_code: str) -> pd.DataFrame:
    financials = load_financials()
    if corp_code not in financials:
        return pd.DataFrame()
    rows = [v for v in financials[corp_code].values()]
    return pd.DataFrame(rows).sort_values("연도")
