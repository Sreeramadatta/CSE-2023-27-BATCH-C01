"""Conservative financial statement row parsing. No inference of missing reported amounts."""
from datetime import date
from decimal import Decimal
import re

SCALES = {"rupee":1, "inr":1, "thousand":1000, "lakh":100000, "lac":100000,
          "million":1000000, "crore":10000000, "billion":1000000000}
LABELS = {
    "income": {
        "revenue_operations": r"revenue from operations|income from operations",
        "other_income": r"other income",
        "total_income": r"total income#?",
        "total_expenses": r"total expenses?",
        "profit_before_tax": r"(?:profit|loss)[/ ()a-z]*?before tax",
        "profit_after_tax": r"(?:profit|loss)[/ ()]*(?:profit|loss)?[/ ()]*(?:after tax|for the (?:period|quarter|year))(?:\s*/\s*(?:year|period))?",
        "eps_basic": r"basic(?: eps)?", "eps_diluted": r"diluted(?: eps)?",
    },
    "balance": {"assets":r"tot\s*al assets", "liabilities":r"total liabilities",
                "equity":r"total equity", "cash_equivalents":r"cash and cash equivalents"},
    "cash_flow": {f"cash_{name}":rf"net cash .*?{name} activities(?:\s*\([abc]\))?"
                  for name in ("operating","investing","financing")}
}
METRICS = [m for group in LABELS.values() for m in group]
UNIT = re.compile(r"\b(thousands?|lakhs?|lacs?|millions?|crores?|billions?|rupees?)\b",re.I)
AMOUNT = re.compile(r"(?:\d+|\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})+,\d{3})(?:\.\d+)?")
DATE = re.compile(r"(March|June|September|December)\s+(30|31),?\s+(20\d\d)",re.I)


def amount(value, unit):
    value = value.replace("−","-").strip()
    if value.lower() in {"", "-", "—", "–", "*", "na", "nil"}:
        return None
    negative = value.startswith("-") or (value.startswith("(") and value.endswith(")"))
    token = value[1:-1] if value.startswith("(") and negative else value[1:] if negative else value
    if not AMOUNT.fullmatch(token):
        raise ValueError("Ambiguous number")
    factor = SCALES[unit.lower().rstrip("s")]
    return Decimal(token.replace(",","")) * (-factor if negative else factor)


def classify(lines):
    """Identify face statements by title and row evidence, excluding narrative notes."""
    h = " ".join(lines[:10]).lower()
    body = " ".join(lines).lower()
    if re.search("notes to (?:the )?(?:un)?audited",h[:170]):
        return ""
    if re.search("balance sheet|statement of assets and liabilities",h) and "current assets" in body:
        return "balance"
    if re.search("statement of cash flows?|cash flow statement",h) and "activities" in body:
        return "cash_flow"
    if re.search(r"financial results|statement of profit (?:and|&) loss",h) and "expenses" in body and "income" in body:
        return "income"
    return ""


def context(lines, kind, doc):
    h = " ".join(lines[:13])
    scope = {s for s in ("consolidated","standalone") if s in h.lower()}
    scope = scope.pop() if len(scope)==1 else "unknown"
    units = list(UNIT.finditer(h))
    unit = next((m[0] for m in units if not m[0].lower().startswith("rupee")), "")
    if not unit and units:
        unit = units[0][0]
    if re.search(r"\b(?:USD|EUR|GBP)\b",h):
        unit = ""
    end = doc["period_end"]
    duration = "unknown"
    if end and doc["document_type"] in {"quarterly","annual"}:
        d = date.fromisoformat(end)
        dates = [m for m in DATE.finditer(h)]
        if dates and dates[0][1].lower()==d.strftime("%B").lower() and int(dates[0][2])==d.day and int(dates[0][3])==d.year:
            if kind=="balance":
                duration="as_at"
            elif kind=="income" and doc["document_type"]=="quarterly" and "quarter" in h.lower():
                duration="quarter"
            elif "half year" in h.lower() and d.month==9:
                duration="half_year"
            elif "year ended" in h.lower() and d.month==3 and "quarter" not in h.lower():
                duration="year"
    return scope,unit,duration


def parse_rows(lines, kind):
    """Return anchored label and raw cells. Only the first supported current column is normalized."""
    for n,line in enumerate(lines,1):
        for metric,pattern in LABELS[kind].items():
            match = re.match(r"^("+pattern+r")\s+(.+)$",line,re.I)
            if not match or re.search(r"exceptional|share of",match[1],re.I) or match[2].lower().startswith("and liabilities"):
                continue
            values=match[2].split()
            if not any(re.search(r"\d",x) for x in values):
                continue
            yield n,metric,match[1],values
            break


def first_value(tokens, unit, eps):
    if not unit:
        return None, "unknown unit"
    if len(tokens)<2:
        return None, "column alignment"
    try:
        value=amount(tokens[0],"INR" if eps else unit)
    except (KeyError,ValueError):
        return None, "ambiguous number"
    if value is None:
        return None, "missing marker"
    if any(re.fullmatch(r"\d+\.\d{3}",v) for v in tokens) or any(
            not re.fullmatch(r"[-–—*]|[-(]?\d[\d,]*(?:\.\d+)?\)?",v) for v in tokens):
        return None, "suspect text layer"
    if (len(tokens)>6 or any(re.fullmatch(r"0\d+",v) for v in tokens)
            or (not eps and len(tokens)>2 and all(v.isdigit() for v in tokens)
                and any(len(v)==3 and len(tokens[i-1])<=2 for i,v in enumerate(tokens) if i))):
        return None, "possible split thousands"
    return value, "candidate"


def column_roles(lines, kind, doc, duration):
    """Annotate the header separately. No numeric inference from displaced cells."""
    dates = max((DATE.findall(s) for s in lines[:16]), key=len, default=[])
    roles = []
    for i,(month,day,year) in enumerate(dates):
        m={"march":3,"june":6,"september":9,"december":12}[month.lower()]
        try:
            end=date(int(year),m,int(day)).isoformat()
        except ValueError:
            return []
        d=duration
        if kind=="income" and doc["document_type"]=="quarterly":
            if len(dates) not in (4,5,6):
                return []
            d="quarter" if i<3 else "year" if m==3 else {9:"half_year",12:"nine_months"}.get(m,"unknown")
        role="current" if end==doc["period_end"] else "comparative"
        if not doc["period_end"]:
            role="historical offer disclosure"
        roles.append(dict(end=end,duration=d,role=role))
    return roles
