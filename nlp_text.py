"""Page-local evidence selection and transparent descriptive signals."""
import re
from collections import Counter,defaultdict
from nlp_assets import CATEGORIES

WORD = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)?")
RISK = {
    "regulatory":r"regulat\w*|compliance|rbi|sebi|licen[cs]\w*|penalt\w*",
    "competition":r"compet\w*|pricing pressure|market share|rivals?",
    "operational":r"operational risks?|interrupt\w*|outages?|security breaches|disrupt\w*|fraud\w*|cyber\w*|system failures?",
    "financial":r"loss(?:es)?|impair\w*|credit risk|default\w*|indebtedness|write.off\w*",
    "liquidity":r"liquidit\w*|working capital|cash flows?|solvency|repay\w*",
    "legal":r"litigat\w*|lawsuits?|disput\w*|proceedings|arbitration|legal action",
    "third_party":r"third[ -]part\w*|depend\w* on|rely on|reliance on|outsourc\w*",
    "uncertainty":r"uncertain\w*|may not|might|could|no assurance|cannot guarantee|subject to",
}
SIGNAL=re.compile(r"\b(?:revenue|margin\w*|operations?|growth|increased?|decreased?|profit\w*|costs?|expenses?|performance|expect\w*|opportunit\w*|proceeds|utili[sz]\w*|demand|customers?|acquisition\w*|payment\w*|outlook|merchant\w*|"+'|'.join(RISK.values())+r")\b",re.I)
ADMIN=re.compile(r"registered office|chartered accountants|auditor.s report|review report|review engagement|audit committee|we have audited|we have reviewed|nothing has come|board meeting|certified true|auditing standards|recognition and measurement|ind as \d|regulation 33|listing obligations|refer (?:to )?(?:note|page)|see .{0,60}page \d|website|@|redseer report|annual general meeting|voting|remuneration|read in conjunction|forward.looking statements|offer document|table of contents|summarised below|set forth below|following table|unless otherwise|basis of preparation",re.I)


def clean(text):
    text=re.sub(r"(?<=[A-Za-z])-\s*\n\s*(?=[a-z])","",text)
    text=re.sub(r"(?im)^\s*(?:page\s+)?\d{1,4}(?:\s+of\s+\d+)?\s*$","",text)
    return " ".join(text.replace("\xad","").replace("\u200b","").split())


def tags(page,kind,disclosed):
    t=page["text"]
    if kind=="prospectus":
        names=disclosed.get(page["page"],set())
        if "use_of_proceeds" in names and "objects" in names:
            return "proceeds"
        if page["section"] in {"risk","business","objects"} and page["section"] in names:
            return page["section"]
    elif kind=="annual":
        if re.search(r"management.s? discussion|management discussion|management discussion & analysis|MD&A",t[:250],re.I):
            return "management"
        if re.search(r"board.s report|governance report",t[:250],re.I):
            return None
        if re.search(r"(?:letter|message) (?:from|to)|dear (?:shareholders|stakeholders)|business overview|financial performance|operational performance",t[:230],re.I):
            return "performance"
    elif kind=="quarterly" and page["section"] not in {"balance","income","cash_flow"}:
        if re.search("standalone",t[:240],re.I):
            return None
        if page["section"]=="notes" or re.search("notes to|management commentary|business update|performance highlights",t[:250],re.I):
            return "results_notes"
    return None


def sentences(text, repeated):
    """Return original contiguous spans and cleaned text. Do not bridge removed table rows."""
    boundaries = re.compile(r"(?<=[.!?])\s+(?=[A-Z“(\d])|\n\s*\n")
    # Keep line boundaries until short headings and rows have been removed.
    groups=[]
    lines=[]
    for raw in text.splitlines():
        x=raw.strip()
        if (not x or x in repeated or re.fullmatch(r"(?:Page )?\d{1,4}",x,re.I)
            or (len(x)<100 and x.isupper()) or re.match(r"^(?:Notes to |One 97 Communications Limited|Annual Report$|Management Discussion|Corporate Overview|Corporate Governance)",x,re.I)
            or len(re.findall(r"\d[\d,]*\.\d+",x))>=4 or re.search(r"\b\d+ +\d+ +\d+ +\d+\b",x)):
            if lines: groups.append("\n".join(lines))
            lines=[]
        else:
            lines.append(raw)
    if lines: groups.append("\n".join(lines))
    for group in groups:
        for original in boundaries.split(group):
            s=clean(original)
            s=re.sub(r"(?<=\.) [a-h]\.$","",s)
            if re.search(r"codm|allocation of\s*resources|single segment|operating segments|information at the revenue level|amount as|total net proceeds [\d,]+|^INR [\d,]+|^note given|^if any or a combination|\bi\.e\.$|\be\.g\.$|the following risks|following risk factors|consult.*advis|selling shareholders|proceeds of the offer for sale|the group is engaged|definition of|\b\d+ [IL] \d+|on a consolidated basis only|ind as 108",s,re.I):
                continue
            words=WORD.findall(s)
            if re.search(r"you should|investment in (?:our )?equity shares|this prospectus|risk factors described|balancing fig|statement includes|engaged in different business|are as follows|amounts? in (?:inr|million)|particulars|[0-9][a-z]{3,}|[a-z]\?[a-z]|dear shareholders|segment reporting|reportable segment|accounting standard|reviewed by|previous period|figures for|pursuant to the approval|as per the requirements|each of the following",s,re.I):
                continue
            if re.search(r"risks and uncertainties that we believe|we have described the risks|wherever required|allocation of resources|state of the affairs|acquisition [\d,]+ and|[a-z]ofINR|March31|particulars|the offer comprises|this offer|investors should|red herring|\b[a-z]+[A-Z]INR",s,re.I):
                continue
            if re.search(r"will not receive any proceeds|summari[sz]ed in the|board of directors at its|dated april 8, 1999|in terms of regulation",s,re.I):
                continue
            if not 12<=len(words)<=100 or not SIGNAL.search(s) or ADMIN.search(s):
                continue
            if not re.match(r'^[“"(A-Z0-9₹]',s) or not re.search(r'[.!?]$',s):
                continue
            if (re.search(r"[\ufffd]|[^\w\s]{4}|[A-Za-z]\d[A-Za-z]|[A-Za-z]{26}",s)
                or sum(len(w)==1 for w in words)>len(words)*.14 or sum(c.isdigit() for c in s)>len(s)*.14):
                continue
            yield original,s


def select(pages,kind,disclosed,cap=8):
    edges=Counter(x.strip() for p in pages for x in p["text"].splitlines()[:2]+p["text"].splitlines()[-2:] if len(x)<90)
    repeated={x for x,v in edges.items() if v>=max(3,len(pages)//5)}
    by=defaultdict(list)
    seen=set()
    stats=Counter()
    for page in pages:
        tag=tags(page,kind,disclosed)
        if not tag:continue
        stats["eligible_pages"]+=1
        if page["ocr_used"] or page["status"]!="text_layer":
            stats["held_ocr_or_sparse"]+=1
            continue
        for raw,s in sentences(page["text"],repeated):
            if tag=="risk" and not re.search(r"\b(?:may|loss|risk|adverse\w*|uncertain\w*|unable|could|might|depend\w*|failure|challenge\w*|regulator\w*)\b",s,re.I):
                continue
            key=re.sub(r"\W+","",s.lower())
            if key in seen:
                stats["duplicates"]+=1
                continue
            seen.add(key)
            by[tag].append(dict(page=page["page"],section=tag,original=raw,text=s,ocr_used=page["ocr_used"]))
    # Round-robin across sections and across pages within a section.
    for tag,items in by.items():
        ranks=Counter()
        def rank(item):
            ranks[item["page"]]+=1
            return ranks[item["page"]]
        items.sort(key=rank)
    stats["candidates"]=sum(map(len,by.values()))
    selected=[]
    while len(selected)<cap and any(by.values()):
        for items in by.values():
            if items and len(selected)<cap:
                selected.append(items.pop(0))
    return selected,stats


def dictionary(text,words):
    tokens=[x.lower() for x in WORD.findall(text)]
    n=len(tokens)
    counts=Counter(c for t in tokens for c in words.get(t,[]))
    return dict(tokens=n,**{k:counts[k] for k in CATEGORIES},
                **{k+"_ratio":counts[k]/n if n else None for k in CATEGORIES},
                lm_polarity=(counts["positive"]-counts["negative"])/n if n else None)


def risks(text):
    return {key:[x.group() for x in re.finditer(r"\b(?:"+pattern+r")\b",text,re.I)]
            for key,pattern in RISK.items()}


def keywords(texts,limit=1500,ngrams=(1,2)):
    """Exploration only. Never export a fitted predictive vocabulary."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    if not texts:return []
    vec=TfidfVectorizer(stop_words="english",max_features=limit,ngram_range=ngrams,
                        token_pattern=r"(?u)\b[a-zA-Z]{3,}\b")
    try:
        matrix=vec.fit_transform(texts)
    except ValueError as e:
        if "empty vocabulary" in str(e):return [[] for _ in texts]
        raise
    names=vec.get_feature_names_out()
    return [sorted(((str(names[i]),float(v)) for i,v in zip(row.indices,row.data)),
                   key=lambda x:(-x[1],x[0]))[:10] for row in matrix.tocsr()]
