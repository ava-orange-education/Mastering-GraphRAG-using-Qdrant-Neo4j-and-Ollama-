"""A small invented corpus for Chapter 1.

Every organisation and person here is fictional, so the example needs no
external data and the failure it shows is fully under our control.

The three BRIDGE passages form a chain. The question asks how Spalato
Biotech is connected to Tiraia Capital. No single passage mentions both
names, and the passage in the middle (about Cadalia Analytics) mentions
neither of the names in the question.
"""

BRIDGE = [
    ("p01", "Spalato Biotech was founded in 2014 in Leeds by Dr Camellia Wall, "
            "who led the company as chief executive for its first six years."),
    ("p02", "Dr Camellia Wall joined the board of Cadalia Analytics as a "
            "non-executive director in 2021."),
    ("p03", "Cadalia Analytics is majority owned by Tiraia Capital, an "
            "investment firm based in Edinburgh."),
]

# Passages about each end of the chain, but not about the link between them.
DISTRACTORS = [
    ("p04", "Spalato Biotech develops diagnostic assays for infectious "
            "disease and employs about 140 people at its Leeds laboratory."),
    ("p05", "In 2019 Spalato Biotech opened a second laboratory in "
            "Manchester to expand its diagnostic assay production."),
    ("p06", "Spalato Biotech reported revenue growth of 18 per cent in its "
            "most recent annual report."),
    ("p07", "Tiraia Capital manages about 2.4 billion pounds across "
            "technology and healthcare investments."),
    ("p08", "Tiraia Capital was founded in 2003 and is headquartered in "
            "Edinburgh, with a smaller office in London."),
    ("p09", "Tiraia Capital announced a new fund focused on data and "
            "analytics businesses in 2022."),
    ("p10", "Cadalia Analytics sells forecasting software to retailers and "
            "has offices in Bristol and Dublin."),
    ("p11", "Dr Camellia Wall holds a doctorate in molecular biology."),
    ("p12", "Rujond Diagnostics is a competitor of Spalato Biotech in "
            "the market for infectious disease assays."),
    ("p13", "Doruth Partners is an investment firm based in Edinburgh that "
            "competes with Tiraia Capital for healthcare deals."),
    ("p14", "Cadalia Analytics hired a new chief financial officer in 2023."),
    ("p15", "Several diagnostics companies in Leeds share a university "
            "research partnership."),
]

PASSAGES = BRIDGE + DISTRACTORS

# The question that needs all three bridge passages.
MULTI_HOP_QUESTION = "How is Spalato Biotech connected to Tiraia Capital?"
BRIDGE_IDS = {pid for pid, _ in BRIDGE}

# A control question that one passage answers on its own.
SINGLE_HOP_QUESTION = "Where is Tiraia Capital headquartered?"
SINGLE_HOP_ID = "p08"