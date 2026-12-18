"""
Demo cases for Sahayak.
These sample profiles demonstrate different
citizen scenarios for scheme discovery.
"""

DEMO_CASES = [

    {
        "id": 1,
        "title": "Student Scholarship",
        "profile": {
            "age": 20,
            "occupation": "student",
            "state": "West Bengal",
            "annual_income": 120000
        },
        "scenario": "A student looking for financial assistance.",
        "expected_behavior": "Show potentially relevant student schemes."
    },

    {
        "id": 2,
        "title": "Farmer Assistance",
        "profile": {
            "age": 45,
            "occupation": "farmer",
            "state": "West Bengal",
            "annual_income": 150000
        },
        "scenario": "A farmer searching for government support.",
        "expected_behavior": "Show potentially relevant agricultural schemes."
    },

    {
        "id": 3,
        "title": "Senior Citizen Pension",
        "profile": {
            "age": 65,
            "occupation": "senior citizen",
            "state": "West Bengal",
            "annual_income": 80000
        },
        "scenario": "A senior citizen looking for pension assistance.",
        "expected_behavior": "Show potentially relevant pension schemes."
    },

    {
        "id": 4,
        "title": "Missing Documents",
        "profile": {
            "age": 25,
            "occupation": "student",
            "state": "West Bengal",
            "annual_income": 100000
        },
        "scenario": "A citizen has incomplete application documents.",
        "expected_behavior": "Identify missing documents and explain next steps."
    }

]
