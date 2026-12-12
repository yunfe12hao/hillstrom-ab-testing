COVARIATE_COLUMNS = [
    "recency",
    "history_segment",
    "history",
    "mens",
    "womens",
    "zip_code",
    "newbie",
    "channel"
]

TREATMENT_COLUMN = "segment"

BINARY_OUTCOMES = ["visit", "conversion"]
CONTINUOUS_OUTCOMES = ["spend"]
OUTCOME_COLUMNS = (
    BINARY_OUTCOMES
    + CONTINUOUS_OUTCOMES
)

CONTROL_GROUP = "No E-Mail"
TREATMENT_GROUPS = [
    "Mens E-Mail",
    "Womens E-Mail"
]
GROUP_ORDER = [
    CONTROL_GROUP,
    *TREATMENT_GROUPS
]

COMPARISONS = [
    ("Mens E-Mail", CONTROL_GROUP),
    ("Womens E-Mail", CONTROL_GROUP),
    ("Mens E-Mail", "Womens E-Mail")
]

EXPECTED_COLUMNS = (
    COVARIATE_COLUMNS
    + [TREATMENT_COLUMN]
    + OUTCOME_COLUMNS
)