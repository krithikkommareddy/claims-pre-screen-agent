# app/code_reference.py
"""
DEMO DATASET ONLY — manually created for educational use. 
Not real, not complete, not suitable for production.
"""

VALID_CPT_CODES = {
    "99213", "99214", "99215",
    "99203", "99204",
    "83036",
    "93000", "93005",
    "71045", "71046",
    "70450", "70480", "70486",
    "72148", "72141",
    "73721",
}

VALID_ICD10_CODES = {
    "I10",
    "E11.9",
    "R07.9",
    "M54.5",
    "J06.9",
    "S72.001A",
    "G43.909",
    "N18.9",
    "M25.561",
}

CPT_RETIRED_MAPPING = {
    "99201": "99202",
    "99202": "99203", 
}

VALID_HCPCS_CODES = {
    "G0438",
    "G0439",
    "J1885",
    "J1100",
}

PRIOR_AUTH_REQUIRED_CPTS = {
    "70450",
    "70480",
    "72148",
    "73721",
}