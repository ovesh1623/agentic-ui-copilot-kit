"""
Predefined form schemas.
Each field dict matches the FormField TypeScript interface on the frontend.
The agent sends these as STATE_SNAPSHOT — the frontend renders whatever it receives.
"""

FORM_SCHEMAS: dict[str, list[dict]] = {
    "passport": [
        {"name": "firstName",        "label": "First Name",           "type": "text",     "value": None, "required": True,  "placeholder": "e.g. John",             "filled": False},
        {"name": "lastName",         "label": "Last Name",            "type": "text",     "value": None, "required": True,  "placeholder": "e.g. Doe",              "filled": False},
        {"name": "dateOfBirth",      "label": "Date of Birth",        "type": "date",     "value": None, "required": True,  "placeholder": "YYYY-MM-DD",            "filled": False},
        {"name": "placeOfBirth",     "label": "Place of Birth",       "type": "text",     "value": None, "required": True,  "placeholder": "City, Country",         "filled": False},
        {"name": "nationality",      "label": "Nationality",          "type": "text",     "value": None, "required": True,  "placeholder": "e.g. British",          "filled": False},
        {"name": "gender",           "label": "Gender",               "type": "select",   "value": None, "required": True,  "options": ["Male", "Female", "Other"], "filled": False},
        {"name": "address",          "label": "Current Address",      "type": "textarea", "value": None, "required": True,  "placeholder": "Full postal address",   "filled": False},
        {"name": "emergencyContact", "label": "Emergency Contact",    "type": "text",     "value": None, "required": False, "placeholder": "Name and phone number", "filled": False},
        {"name": "travelDestination","label": "Travel Destination(s)","type": "text",     "value": None, "required": False, "placeholder": "Countries you plan to visit", "filled": False},
    ],

    "visa": [
        {"name": "firstName",         "label": "First Name",            "type": "text",   "value": None, "required": True,  "placeholder": "e.g. John",                  "filled": False},
        {"name": "lastName",          "label": "Last Name",             "type": "text",   "value": None, "required": True,  "placeholder": "e.g. Doe",                   "filled": False},
        {"name": "dateOfBirth",       "label": "Date of Birth",         "type": "date",   "value": None, "required": True,  "placeholder": "YYYY-MM-DD",                 "filled": False},
        {"name": "nationality",       "label": "Nationality",           "type": "text",   "value": None, "required": True,  "placeholder": "e.g. British",               "filled": False},
        {"name": "passportNumber",    "label": "Passport Number",       "type": "text",   "value": None, "required": True,  "placeholder": "e.g. 123456789",             "filled": False},
        {"name": "passportExpiry",    "label": "Passport Expiry Date",  "type": "date",   "value": None, "required": True,  "placeholder": "YYYY-MM-DD",                 "filled": False},
        {"name": "destinationCountry","label": "Destination Country",   "type": "text",   "value": None, "required": True,  "placeholder": "e.g. United States",         "filled": False},
        {"name": "purposeOfVisit",    "label": "Purpose of Visit",      "type": "select", "value": None, "required": True,  "options": ["Tourism", "Business", "Study", "Work", "Medical", "Transit"], "filled": False},
        {"name": "arrivalDate",       "label": "Intended Arrival Date", "type": "date",   "value": None, "required": True,  "placeholder": "YYYY-MM-DD",                 "filled": False},
        {"name": "departureDate",     "label": "Intended Departure Date","type": "date",  "value": None, "required": True,  "placeholder": "YYYY-MM-DD",                 "filled": False},
        {"name": "accommodation",     "label": "Accommodation Address", "type": "textarea","value": None, "required": False, "placeholder": "Hotel or host address",      "filled": False},
    ],

    "driving_license": [
        {"name": "firstName",            "label": "First Name",               "type": "text",    "value": None,  "required": True,  "placeholder": "e.g. John",                      "filled": False},
        {"name": "lastName",             "label": "Last Name",                "type": "text",    "value": None,  "required": True,  "placeholder": "e.g. Doe",                       "filled": False},
        {"name": "dateOfBirth",          "label": "Date of Birth",            "type": "date",    "value": None,  "required": True,  "placeholder": "YYYY-MM-DD",                     "filled": False},
        {"name": "address",              "label": "Current Address",          "type": "textarea","value": None,  "required": True,  "placeholder": "Full postal address",            "filled": False},
        {"name": "licenseClass",         "label": "Licence Class",            "type": "select",  "value": None,  "required": True,  "options": ["Car (B)", "Motorcycle (A)", "HGV (C)", "Bus (D)", "Moped (AM)"], "filled": False},
        {"name": "currentLicenseNumber", "label": "Current Licence Number",   "type": "text",    "value": None,  "required": False, "placeholder": "If renewing",                    "filled": False},
        {"name": "eyeTestDeclaration",   "label": "Eye Test Declaration",     "type": "boolean", "value": False, "required": True,  "placeholder": "I confirm I meet the eyesight standard", "filled": False},
        {"name": "medicalDeclaration",   "label": "Medical Declaration",      "type": "boolean", "value": False, "required": True,  "placeholder": "I have no medical conditions affecting driving", "filled": False},
    ],
}

# Friendly metadata per form type
FORM_METADATA: dict[str, dict] = {
    "passport": {
        "formTitle": "Passport Application",
        "formDescription": "Let me help you fill out your passport application step by step.",
    },
    "visa": {
        "formTitle": "Visa Application",
        "formDescription": "Let me guide you through your visa application.",
    },
    "driving_license": {
        "formTitle": "Driving Licence Application",
        "formDescription": "Let me help you complete your driving licence application.",
    },
}

# Dummy data for the quick-fill demo shortcut
DUMMY_DATA: dict[str, dict] = {
    "passport": {
        "firstName": "Sarah", "lastName": "Johnson", "dateOfBirth": "1988-04-12",
        "placeOfBirth": "London, UK", "nationality": "British", "gender": "Female",
        "address": "42 Maple Street, London, SW1A 1AA", "emergencyContact": "Mark Johnson +44 7700 900123",
        "travelDestination": "France, Spain, Italy",
    },
    "visa": {
        "firstName": "Sarah", "lastName": "Johnson", "dateOfBirth": "1988-04-12",
        "nationality": "British", "passportNumber": "GB1234567",
        "passportExpiry": "2030-06-15", "destinationCountry": "United States",
        "purposeOfVisit": "Tourism", "arrivalDate": "2025-07-10", "departureDate": "2025-07-24",
        "accommodation": "The Plaza Hotel, 768 5th Ave, New York, NY 10019",
    },
    "driving_license": {
        "firstName": "Sarah", "lastName": "Johnson", "dateOfBirth": "1988-04-12",
        "address": "42 Maple Street, London, SW1A 1AA", "licenseClass": "Car (B)",
        "currentLicenseNumber": "JOHNS804128SJ9AB", "eyeTestDeclaration": True, "medicalDeclaration": True,
    },
}
