import argparse
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, List

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError, Page
from openpyxl import Workbook


DEFAULT_BRAND_PATH = input("Enter brand name (Press Enter for default): ")  # path fragment used by Dubicars for the brand page
DEFAULT_OUTFILE = "dubicars_new_cars.xlsx"
DEFAULT_TIMEOUT = 30000  # ms
if not DEFAULT_BRAND_PATH:
	DEFAULT_BRAND_PATH = "toyota"


# ---------------------------------------------------------------------------
# Utility printing helpers
# ---------------------------------------------------------------------------

def log(msg: str, *, end: str = "\n", flush: bool = True) -> None:
    """Lightweight print wrapper so we can later redirect / silence easily."""
    print(msg, end=end, flush=flush)


def hr(char: str = "-", width: int = 60) -> None:
    log(char * width)


# ---------------------------------------------------------------------------
# Core scraping logic
# ---------------------------------------------------------------------------

def scrape_brand(page: Page, brand_path: str, *, verbose: bool = True) -> List[dict]:
    """Scrape the first brand page and return list of row dicts.

    Parameters
    ----------
    page: Playwright Page instance.
    brand_path: e.g. "toyota" -> https://www.dubicars.com/new-cars/toyota
    verbose: print progress.
    """
    url = f"https://www.dubicars.com/new-cars/{brand_path.strip('/')}"
    if verbose:
        log(f"Navigating to: {url}")
    page.goto(url, wait_until="domcontentloaded")

    # wait for at least one car card to appear
    if verbose:
        log("Waiting for car cards...")
    try:
        page.wait_for_selector("li.car", timeout=DEFAULT_TIMEOUT)
    except PlaywrightTimeoutError:
        if verbose:
            log("Timed out waiting for car cards. Returning empty list.")
        return []

    car_cards = page.query_selector_all("li.car")
    total = len(car_cards)
    if verbose:
        log(f"Found {total} car cards.")

    rows = []
    car_no = 1
    for card in car_cards:
        try:
            brand_model_el = card.query_selector("a.fw-600")
            price_el = card.query_selector("div.price-range")
            image_el = card.query_selector("img.thumbnail")

            link = brand_model_el.get_attribute("href") if brand_model_el else None

            # Skip if essential fields are missing
            if not brand_model_el or not price_el or not link:
                if verbose:
                    log(f"[skip] Card {car_no}: missing essential field(s).")
                continue

            row = {
                "Scraped Date": datetime.now().strftime("%Y-%m-%d"),
                "Car No": car_no,
                "Brand/Model": brand_model_el.inner_text().strip(),
                "Price": price_el.inner_text().strip(),
                "Listing URL": f"https://www.dubicars.com{link}",
                "Image URL": image_el.get_attribute("src") if image_el else "",
            }
            rows.append(row)
            if verbose:
                log(f"[ok ] Card {car_no}: {row['Brand/Model']}")
            car_no += 1
        except Exception as exc:  # broad catch so build doesn't abort mid-loop
            if verbose:
                log(f"[err] Card {car_no}: {exc}")
            continue

    return rows


# ---------------------------------------------------------------------------
# Excel writing
# ---------------------------------------------------------------------------

def rows_to_workbook(rows: List[dict], *, sheet_name: str = "Dubicars New Cars") -> Workbook:
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    headers = ["Scraped Date", "Car No", "Brand/Model", "Price", "Listing URL", "Image URL"]
    ws.append(headers)
    for row in rows:
        ws.append([
            row.get("Scraped Date", ""),
            row.get("Car No", ""),
            row.get("Brand/Model", ""),
            row.get("Price", ""),
            row.get("Listing URL", ""),
            row.get("Image URL", ""),
        ])
    return wb


# ---------------------------------------------------------------------------
# High-level wrapper
# ---------------------------------------------------------------------------

def scrape_dubicars_to_xlsx(
    *,
    brand_path: str = DEFAULT_BRAND_PATH,
    outfile: str = DEFAULT_OUTFILE,
    headless: bool = True,
    verbose: bool = True,
) -> int:
    """Scrape and write Excel. Returns number of rows written (excl header)."""

    if verbose:
        hr()
        log("Starting Dubicars scrape...")
        log(f"Brand path: {brand_path}")
        log(f"Headless: {headless}")

    # Launch Playwright and browser
    with sync_playwright() as p:
        if verbose:
            log("Launching Chromium...")
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context()
        page = context.new_page()

        rows = scrape_brand(page, brand_path, verbose=verbose)

        if verbose:
            log(f"Scraped {len(rows)} rows. Writing workbook...")
        wb = rows_to_workbook(rows)

        # ensure destination directory exists
        out_path = Path(outfile).expanduser().resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        wb.save(out_path)
        if verbose:
            log(f"Workbook saved: {out_path}")

        browser.close()
        if verbose:
            log("Browser closed. Done.")
            hr()

    return len(rows)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Scrape new-car listings from Dubicars to Excel.")
    p.add_argument("--brand", default=DEFAULT_BRAND_PATH, help="Brand path segment (e.g. 'toyota', 'nissan').")
    p.add_argument("--outfile", default=DEFAULT_OUTFILE, help="Output XLSX filename.")
    p.add_argument("--headed", action="store_true", help="Run with a visible browser window (overrides headless).")
    p.add_argument("--quiet", action="store_true", help="Suppress progress prints.")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_arg_parser().parse_args(argv)
    headless = not args.headed
    verbose = not args.quiet
    try:
        rows = scrape_dubicars_to_xlsx(
            brand_path=args.brand,
            outfile=args.outfile,
            headless=headless,
            verbose=verbose,
        )
        if verbose:
            log(f"Total rows written (excluding header): {rows}")
        return 0
    except Exception as exc:  # top-level catch so EXE shows message
        log("Fatal error during scrape:")
        log(str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
