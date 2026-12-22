"""Pilot keys are internal. Identity evidence is the general information table in NSE filings."""
from sources import IX, NY
from discover import PAGES
from results import PAYTM

CHANGE = "https://nsearchives.nseindia.com/content/circulars/CML67420.pdf"
BONUS = "https://nsearchives.nseindia.com/corporate/NYKAA_12112022122154_AllotmentofBonusShares.pdf"
PILOT = {
    "pa": ("One 97 Communications Limited", "PAYTM", "543396", "INE982J01020",
           "2021-11-18", PAYTM, IX[1], "one97communications"),
    "et": ("Eternal Limited", "ETERNAL", "543320", "INE758T01015",
           "2021-07-23", PAGES["et"], IX[3], "zomatolimited"),
    "ny": ("FSN E-Commerce Ventures Limited", "NYKAA", "543384", "INE388Y01029",
           "2021-11-10", NY, IX[0], "fsnecommerceventures"),
    "sw": ("Swiggy Limited", "SWIGGY", "544285", "INE00H001014",
           "2024-11-13", PAGES["sw"], IX[2], "swiggylimited"),
}


IPO = {
    "pa": ("2021-11-08", "2021-11-10", 2150, "https://ir.paytm.com/faqs"),
    "et": ("2021-07-14", "2021-07-16", 76, "https://nsearchives.nseindia.com/corporate/ZomatoOutcomeSigned_19052023161425.pdf#page=12"),
    "ny": ("2021-10-28", "2021-11-01", 1125, "https://archives.nseindia.com/corporate/NYKAA_10112021203719_FSNECommerceNykaaBoardMeetingIntimation.pdf"),
    "sw": ("2024-11-06", "2024-11-08", 390, "https://nsearchives.nseindia.com/web/sites/default/files/2024-11/PR_list_12112024.pdf"),
}


def companies():
    for key, (name, symbol, code, isin, listing, ir, source, _) in PILOT.items():
        yield dict(company_id=key, legal_name=name, nse_symbol=symbol,
                   bse_scrip_code=code, isin=isin, listing_date=listing,
                   investor_relations_url=ir, source_url=source,
                   former_names="Zomato Limited" if key == "et" else None,
                   historical_symbols="ZOMATO" if key == "et" else None,
                   verified_at="2026-12-21", verification_status="NSE identity checked",
                   ipo_open_date=IPO[key][0], ipo_close_date=IPO[key][1], issue_price=IPO[key][2],
                   ipo_source=PAGES["ipo_"+key], listing_source=IPO[key][3],
                   brand_name={"pa":"Paytm", "ny":"Nykaa", "sw":"Swiggy", "et":"Zomato"}[key],
                   known_limitations="Historical names, sector classification and vendor ticker mapping incomplete")


ACTIONS = [
    dict(company_id="et", event="ZOMATO to ETERNAL", effective_date="2025-04-09",
         announcement_date="2025-04-03", source_url=CHANGE),
    dict(company_id="ny", event="Bonus allotment (ex-date pending)", announcement_date="2022-11-12",
         source_url=BONUS),
]
