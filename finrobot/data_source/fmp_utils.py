import os
import requests
import numpy as np
import pandas as pd
from datetime import datetime
from ..utils import decorate_all_methods, get_next_weekday

# from finrobot.utils import decorate_all_methods, get_next_weekday
from functools import wraps
from typing import Annotated, List

FMP_STABLE_BASE_URL = "https://financialmodelingprep.com/stable"
FMP_REQUEST_TIMEOUT = 20


def _fetch_fmp_json(endpoint: str, params: dict | None = None):
    request_params = {"apikey": fmp_api_key}
    if params:
        request_params.update({k: v for k, v in params.items() if v is not None})

    response = requests.get(
        f"{FMP_STABLE_BASE_URL}/{endpoint.lstrip('/')}",
        params=request_params,
        timeout=FMP_REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    return response.json()


def _normalize_fmp_records(data) -> list[dict]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return [data]
    return []


def init_fmp_api(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        global fmp_api_key
        if os.environ.get("FMP_API_KEY") is None:
            print("Please set the environment variable FMP_API_KEY to use the FMP API.")
            return None
        else:
            fmp_api_key = os.environ["FMP_API_KEY"]
            print("FMP api key found successfully.")
            return func(*args, **kwargs)

    return wrapper


@decorate_all_methods(init_fmp_api)
class FMPUtils:

    def get_target_price(
        ticker_symbol: Annotated[str, "ticker symbol"],
        date: Annotated[str, "date of the target price, should be 'yyyy-mm-dd'"],
    ) -> str:
        """Get the target price for a given stock using the current FMP stable API."""
        del date  # Stable FMP exposes consensus/summary endpoints rather than the legacy dated feed.
        try:
            data = _fetch_fmp_json("price-target-consensus", {"symbol": ticker_symbol})
            normalized_data = _normalize_fmp_records(data)
            if normalized_data:
                target_info = normalized_data[0]
                estimates = [
                    target_info.get("targetLow"),
                    target_info.get("targetConsensus"),
                    target_info.get("targetHigh"),
                ]
                estimates = [value for value in estimates if value is not None]
                if estimates:
                    return f"{np.min(estimates)} - {np.max(estimates)} (md. {np.median(estimates)})"

            summary_data = _fetch_fmp_json("price-target-summary", {"symbol": ticker_symbol})
            normalized_summary = _normalize_fmp_records(summary_data)
            if normalized_summary:
                summary = normalized_summary[0]
                fallback = summary.get("lastYearAvgPriceTarget")
                if fallback is not None:
                    return str(fallback)
            return "N/A"
        except requests.exceptions.RequestException as e:
            return f"Failed to retrieve data: {e}"

    def get_sec_report(
        ticker_symbol: Annotated[str, "ticker symbol"],
        fyear: Annotated[
            str,
            "year of the 10-K report, should be 'yyyy' or 'latest'. Default to 'latest'",
        ] = "latest",
    ) -> str:
        """Get the url and filing date of the 10-K report for a given stock and year."""
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            start_year = datetime.now().year - 10
            data = _fetch_fmp_json(
                "sec-filings-search/symbol",
                {
                    "symbol": ticker_symbol,
                    "formType": "10-K",
                    "from": f"{start_year}-01-01",
                    "to": today,
                    "limit": 100,
                    "page": 0,
                },
            )
            if not data:
                return "No filing data returned"

            filing_url = None
            filing_date = None
            if fyear == "latest":
                filing_url = data[0].get("finalLink")
                filing_date = data[0].get("filingDate") or data[0].get("fillingDate")
            else:
                for filing in data:
                    filing_date = filing.get("filingDate") or filing.get("fillingDate")
                    if filing_date and filing_date.split("-")[0] == fyear:
                        filing_url = filing.get("finalLink")
                        break

            return f"Link: {filing_url}\nFiling Date: {filing_date}"
        except requests.exceptions.RequestException as e:
            return f"Failed to retrieve data: {e}"

    def get_historical_market_cap(
        ticker_symbol: Annotated[str, "ticker symbol"],
        date: Annotated[str, "date of the market cap, should be 'yyyy-mm-dd'"],
    ) -> str:
        """Get the historical market capitalization for a given stock on a given date."""
        date = get_next_weekday(date).strftime("%Y-%m-%d")
        try:
            data = _fetch_fmp_json(
                "historical-market-capitalization",
                {"symbol": ticker_symbol, "limit": 100, "from": date, "to": date},
            )
            if not data:
                return "No market cap data available"
            return data[0]["marketCap"]
        except requests.exceptions.RequestException as e:
            return f"Failed to retrieve data: {e}"

    def get_historical_bvps(
        ticker_symbol: Annotated[str, "ticker symbol"],
        target_date: Annotated[str, "date of the BVPS, should be 'yyyy-mm-dd'"],
    ) -> str:
        """Get the historical book value per share for a given stock on a given date."""
        data = _fetch_fmp_json("key-metrics", {"symbol": ticker_symbol, "limit": 40})

        if not data:
            return "No data available"

        closest_data = None
        min_date_diff = float("inf")
        target_date = datetime.strptime(target_date, "%Y-%m-%d")
        for entry in data:
            date_of_data = datetime.strptime(entry["date"], "%Y-%m-%d")
            date_diff = abs(target_date - date_of_data).days
            if date_diff < min_date_diff:
                min_date_diff = date_diff
                closest_data = entry

        if closest_data:
            return closest_data.get("bookValuePerShare", "No BVPS data available")
        return "No close date data found"

    def get_financial_metrics(
        ticker_symbol: Annotated[str, "ticker symbol"],
        years: Annotated[int, "number of the years to search from, default to 4"] = 4,
    ) -> pd.DataFrame:
        """Get the financial metrics for a given stock for the last ``years`` years."""
        df = pd.DataFrame()

        income_data = _fetch_fmp_json("income-statement", {"symbol": ticker_symbol, "limit": years})
        key_metrics_data = _fetch_fmp_json("key-metrics", {"symbol": ticker_symbol, "limit": years})
        ratios_data = _fetch_fmp_json("ratios", {"symbol": ticker_symbol, "limit": years})

        for year_offset in range(min(years, len(income_data), len(key_metrics_data), len(ratios_data))):
            metrics = {
                "Revenue": round(income_data[year_offset]["revenue"] / 1e6),
                "Revenue Growth": "{}%".format(
                    round(
                        (
                            (income_data[year_offset]["revenue"] - income_data[year_offset - 1]["revenue"])
                            / income_data[year_offset - 1]["revenue"]
                        ) * 100,
                        1,
                    )
                ),
                "Gross Revenue": round(income_data[year_offset]["grossProfit"] / 1e6),
                "Gross Margin": round((income_data[year_offset]["grossProfit"] / income_data[year_offset]["revenue"]), 2),
                "EBITDA": round(income_data[year_offset]["ebitda"] / 1e6),
                "EBITDA Margin": round((income_data[year_offset]["ebitda"] / income_data[year_offset]["revenue"]), 2),
                "FCF": round(
                    key_metrics_data[year_offset]["enterpriseValue"]
                    / key_metrics_data[year_offset]["evToOperatingCashFlow"]
                    / 1e6
                ),
                "FCF Conversion": round(
                    (
                        key_metrics_data[year_offset]["enterpriseValue"]
                        / key_metrics_data[year_offset]["evToOperatingCashFlow"]
                    )
                    / income_data[year_offset]["netIncome"],
                    2,
                ),
                "ROIC": "{}%".format(round((key_metrics_data[year_offset]["returnOnInvestedCapital"]) * 100, 1)),
                "EV/EBITDA": round((key_metrics_data[year_offset]["evToEBITDA"]), 2),
                "PE Ratio": round(ratios_data[year_offset]["priceToEarningsRatio"], 2),
                "PB Ratio": round(ratios_data[year_offset]["priceToBookRatio"], 2),
            }
            year = income_data[year_offset]["date"][:4]
            df[year] = pd.Series(metrics)

        df = df.sort_index(axis=1)
        return df

    def get_competitor_financial_metrics(
        ticker_symbol: Annotated[str, "ticker symbol"],
        competitors: Annotated[List[str], "list of competitor ticker symbols"],
        years: Annotated[int, "number of the years to search from, default to 4"] = 4,
    ) -> dict:
        """Get financial metrics for the company and its competitors."""
        all_data = {}
        symbols = [ticker_symbol] + competitors

        for symbol in symbols:
            income_data = _fetch_fmp_json("income-statement", {"symbol": symbol, "limit": years})
            ratios_data = _fetch_fmp_json("ratios", {"symbol": symbol, "limit": years})
            key_metrics_data = _fetch_fmp_json("key-metrics", {"symbol": symbol, "limit": years})

            metrics = {}
            for year_offset in range(min(years, len(income_data), len(ratios_data), len(key_metrics_data))):
                revenue_growth = None
                if year_offset > 0 and income_data[year_offset - 1]["revenue"] != 0:
                    revenue_growth = "{}%".format(
                        round(
                            (
                                income_data[year_offset]["revenue"] - income_data[year_offset - 1]["revenue"]
                            )
                            / income_data[year_offset - 1]["revenue"]
                            * 100,
                            1,
                        )
                    )

                ev_to_operating_cash_flow = key_metrics_data[year_offset]["evToOperatingCashFlow"]
                fcf_conversion = None
                if ev_to_operating_cash_flow not in (0, None):
                    fcf_conversion = round(
                        key_metrics_data[year_offset]["enterpriseValue"]
                        / ev_to_operating_cash_flow
                        / income_data[year_offset]["netIncome"],
                        2,
                    )

                metrics[year_offset] = {
                    "Revenue": round(income_data[year_offset]["revenue"] / 1e6),
                    "Revenue Growth": revenue_growth,
                    "Gross Margin": round((income_data[year_offset]["grossProfit"] / income_data[year_offset]["revenue"]), 2),
                    "EBITDA Margin": round((income_data[year_offset]["ebitda"] / income_data[year_offset]["revenue"]), 2),
                    "FCF Conversion": fcf_conversion,
                    "ROIC": "{}%".format(round((key_metrics_data[year_offset]["returnOnInvestedCapital"]) * 100, 1)),
                    "EV/EBITDA": round((key_metrics_data[year_offset]["evToEBITDA"]), 2),
                }

            df = pd.DataFrame.from_dict(metrics, orient="index")
            df = df.sort_index(axis=1)
            all_data[symbol] = df

        return all_data


if __name__ == "__main__":
    from finrobot.utils import register_keys_from_json

    register_keys_from_json("config_api_keys")
    FMPUtils.get_sec_report("NEE", "2024")
