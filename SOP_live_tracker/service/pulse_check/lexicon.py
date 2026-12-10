"""Word lists for the deterministic checks. Each list comes from the ruleset document (Pulse_LLM_Check.md);
where the document ends a list with "…" a few unambiguous terms of the same kind are added (marked +).
Terms the document calls ambiguous are never fixed automatically (C7 -> confirm)."""
from __future__ import annotations

import re

FILLERS = {"uh", "umm", "hmm", "umhm", "uhuh", "huh", "tch"}
NONSOP_FILLER_MAP = {"ah": "uh", "eh": "uh", "ahh": "uh", "ehh": "uh", "uhh": "uh", "um": "umm", "uhm": "umm",
                     "ummm": "umm", "hm": "hmm", "hmmm": "hmm", "mm": "hmm", "mmm": "hmm", "mhm": "umhm",
                     "uh-huh": "uhuh", "mm-hmm": "umhm"}
ALL_FILLERS = FILLERS | set(NONSOP_FILLER_MAP)
NATIVE_FILLERS = {"હમ્મ": "hmm", "હમ્": "hmm", "હ્મ": "hmm", "હ્મ્મ": "hmm", "ઉમ્મ": "umm", "ઉમ્": "umm",
                  "హ్మ్": "hmm", "హ్మ్మ్": "hmm", "హుమ్": "hmm", "ఉమ్": "umm", "ఉమ్మ్": "umm", "ఊమ్": "umm"}

GU_SUFFIXES = {"માં", "થી", "નું", "ની", "નાં", "માંથી", "વાળો", "વાળી", "વાળું", "વાળા"}
TE_SUFFIXES = {"ఉ", "లో", "కి", "కు", "తో", "ని", "ను"}
GU_HONORIFICS = ["બહેન", "ભાઈ", "ભઈ", "બેન", "બા"]
NOT_NAMES = {"Doctor", "Dr", "Sir", "Madam", "Okay", "Ok", "So", "And", "But", "The", "Yes", "No", "Hello", "Hi",
             "Thank", "Thanks", "Please", "Then", "Also", "Mother", "Father"}

NATIVE_ENGLISH = {
    # Gujarati script
    "ડૉક્ટર": "Doctor", "ડોક્ટર": "Doctor", "ડોકટર": "Doctor", "નંબર": "number", "ચેક": "check",
    "રિપોર્ટ": "report", "રીપોર્ટ": "report", "ટેસ્ટ": "test", "ટેબ્લેટ": "tablet", "ટેબલેટ": "tablet",
    "સુગર": "sugar", "શુગર": "sugar", "પ્રોબ્લેમ": "problem", "પ્રોબ્લમ": "problem", "ટાઈમ": "time",
    "ટાઇમ": "time", "ફોન": "phone", "સર": "sir", "મેડમ": "madam", "ઓકે": "okay", "નોર્મલ": "normal",
    "બીપી": "[B P]{BP}",
    # Telugu script
    "డాక్టర్": "Doctor", "డాక్టరు": "Doctor", "నంబర్": "number", "నెంబర్": "number", "చెక్": "check",
    "రిపోర్ట్": "report", "రిపోర్టు": "report", "టెస్ట్": "test", "టెస్టు": "test", "టాబ్లెట్": "tablet",
    "షుగర్": "sugar", "ప్రాబ్లమ్": "problem", "ప్రాబ్లం": "problem", "టైమ్": "time", "టైం": "time",
    "ఫోన్": "phone", "సార్": "sir", "మేడమ్": "madam", "మేడం": "madam", "ఓకే": "okay", "నార్మల్": "normal",
    "పెయిన్": "pain", "బీపీ": "[B P]{BP}",
}
NATIVE_PLACES = {"મુંબઈ": "Mumbai", "મુંબઇ": "Mumbai", "પુણે": "Pune", "પૂણે": "Pune", "పుణె": "Pune", "పూణే": "Pune",
                 "દિલ્હી": "Delhi", "ఢిల్లీ": "Delhi", "અમદાવાદ": "Ahmedabad", "વડોદરા": "Vadodara",
                 "રાજકોટ": "Rajkot", "હૈદરાબાદ": "Hyderabad", "హైదరాబాద్": "Hyderabad", "ચેન્નાઈ": "Chennai",
                 "చెన్నై": "Chennai", "విజయవాడ": "Vijayawada", "గుంటూరు": "Guntur", "వరంగల్": "Warangal",
                 "బెంగళూరు": "Bangalore", "બેંગલોર": "Bangalore"}

# P4: a clip that ends on one of these ends on a complete statement
COMPLETE_ENDERS = {"છે", "છું", "છો", "છીએ", "નથી", "હતું", "હતી", "હતો", "હતા", "હતાં", "હશે", "થશે", "ગયું", "ગઈ",
                   "ગયો", "ગયા", "દેજો", "રાખજો", "કરજો", "લેજો", "આપજો",
                   "ఉంది", "లేదు", "ఉన్నాయి", "ఉన్నారు", "ఉంటుంది", "అయింది", "వచ్చింది", "చేశారు", "చెప్పారు",
                   "ఉండేది", "అవుతుంది", "అవుతది"}
TE_RHETORICAL = {"అవునా", "కదా"}
TE_QUESTION_WORDS = {"ఉందా", "ఉన్నాయా", "చేశారా", "వచ్చిందా", "అర్థమైందా", "తెలుసా", "సరేనా"}
TE_QUESTION_END = r"(?:ందా|న్నాయా|న్నారా|ారా|ావా|ుసా)$"

MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
               "November", "December"]
MONTHS = {m.lower() for m in MONTH_NAMES}

DIAGNOSES = {"epilepsy", "paralysis", "autism", "acne", "fracture", "lipoma", "effusion", "proteinuria",
             "hyperactivity", "rigidity", "bradykinesia", "insomnia", "cirrhosis", "anxiety", "depression",
             # +
             "diabetes", "hypertension", "asthma", "arthritis", "migraine", "pneumonia", "tuberculosis", "jaundice",
             "anaemia", "anemia", "hypothyroidism", "hyperthyroidism", "psoriasis", "eczema", "gastritis",
             "sinusitis", "bronchitis", "osteoporosis", "spondylosis", "dengue", "malaria", "typhoid", "cataract",
             "glaucoma", "hernia", "dementia", "schizophrenia", "osteoarthritis"}
DRUGS = {"antibiotic", "antibiotics", "steroid", "steroids", "painkiller", "painkillers", "probiotic", "probiotics",
         "immunosuppressant", "immunosuppressants", "expectorant", "expectorants", "anxiolytic", "anxiolytics",
         "glutamine", "carnosine",
         # +
         "antacid", "antacids", "antihistamine", "antihistamines", "multivitamin", "multivitamins"}
THERAPIES = {"chemotherapy", "physiotherapy", "homeopathy", "radiotherapy"}
TESTS = {"biopsy", "biopsies", "endoscopy", "excision", "nebulization", "nebulisation", "sonography", "potassium",
         "haemoglobin", "hemoglobin",
         # +
         "colonoscopy", "mammography", "angiography", "angioplasty", "dialysis", "creatinine", "ferritin",
         "bilirubin"}
SPECIALISTS = {"psychiatrist", "physician", "dietitian", "dietician", "endocrinologist", "dermatologist",
               "anesthetist", "anaesthetist", "counselor", "counsellor",
               # +
               "cardiologist", "neurologist", "gynaecologist", "gynecologist", "urologist", "nephrologist",
               "oncologist", "gastroenterologist", "pulmonologist", "physiotherapist", "psychologist",
               "paediatrician", "pediatrician", "neurosurgeon", "surgeon", "orthopaedician", "rheumatologist",
               "ophthalmologist", "radiologist", "pathologist"}
VITALS_SINGLE = {"pulse", "weight", "saturation"}
CAPITALISE = {**{w: "diagnosis" for w in DIAGNOSES}, **{w: "drug" for w in DRUGS}, **{w: "therapy" for w in THERAPIES},
              **{w: "test" for w in TESTS}, **{w: "specialist" for w in SPECIALISTS},
              **{w: "vital" for w in VITALS_SINGLE}}
AMBIGUOUS = {"infection", "infections", "allergy", "allergies", "inflammation", "lesion", "lesions", "tear",
             "narrowing", "radiation", "chemo", "transplant", "insulin", "cholesterol", "calcium", "iron", "zinc",
             "cancer", "stroke"}
AMBIGUOUS_PHRASES = {"blood test", "dust allergy", "bacterial infection"}
MULTIWORD = {"heart rate", "fungal infection", "heart attack", "uric acid", "blood pressure", "fatty liver",
             "frozen shoulder", "kidney stone", "kidney stones", "respiratory rate", "pulse rate", "deviated septum",
             "hip replacement", "knee replacement", "urinary tract infection", "liver function test",
             "kidney function test", "complete blood count", "vitamin d", "thyroid profile", "lipid profile",
             "blood sugar", "ultrasound abdomen"}
VITAL_TERMS = {"heart rate", "blood pressure", "respiratory rate", "pulse rate"}
FUNCTION_WORDS = {"of", "and", "in", "the", "with", "to", "for"}
LATERALITY = {"left", "right"}
SYMPTOMS = {"fever", "cough", "cold", "vomiting", "headache", "pain", "weakness", "swelling", "itching", "burning",
            "giddiness", "dizziness", "nausea", "acidity", "tingling", "numbness", "breathlessness", "fatigue"}
OVERCAP_ALWAYS = {"okay", "so", "sir", "madam", "in"}
OVERCAP = SYMPTOMS | OVERCAP_ALWAYS | {"auscultation", "it's", "let", "suppose", "wait", "house", "office", "patient",
                                      "machine"}
BODY_PARTS = {"liver", "kidney", "heart", "lung", "lungs", "stomach", "abdomen", "chest", "knee", "hip", "shoulder",
              "spine", "back", "head", "neck", "eye", "eyes", "ear", "ears", "nose", "throat", "skin", "hand", "leg",
              "foot", "antral", "antrum", "body", "fundus", "colon", "uterus", "ovary", "breast", "brain", "bladder",
              "prostate"}
PROCEDURE_HEADS = {"biopsy", "biopsies", "replacement", "resection", "excision", "surgery", "repair"}
LIST_TERMS = DIAGNOSES | SYMPTOMS | {"cough", "cold"}

NUMBER_MISSPELL = {"ninty": "ninety", "nintey": "ninety", "fourty": "forty", "nineth": "ninth", "twelth": "twelfth",
                   "fiveth": "fifth", "eightth": "eighth"}
KNOWN_MISSPELL = {"atleast": "at least", "upto": "up to", "apetite": "appetite", "eveything": "everything",
                  "scannning": "scanning", "banglore": "bangalore", "recieve": "receive", "recieved": "received",
                  "recieving": "receiving", "pateint": "patient", "pateints": "patients", "medicin": "medicine",
                  "tablate": "tablet", "tablates": "tablets", "definately": "definitely"}
MEDICAL_MISSPELL = {"hypertention": "hypertension", "opthalmologist": "ophthalmologist",
                    "opthalmology": "ophthalmology", "opthalmic": "ophthalmic"}

TEST_TAILS = {"scan", "brain", "abdomen", "chest", "spine", "angio", "angiography", "contrast", "plain", "endoscopy",
              "pelvis", "neck", "head", "knee", "thorax"}
TEST_HEADS = {"upper", "lower", "urine", "serum"}
DRUG_SUFFIXES = {"XT", "XR", "SR", "CR", "DS", "LS", "LC", "MD", "NT", "ER", "CV", "DSR", "ODT"}
NOT_DRUG_HEADS = {"tablet", "tab", "capsule", "cap", "syrup", "injection", "inj", "vitamin", "omega", "stage", "grade",
                  "type", "class", "phase", "part", "level", "day", "week", "month", "year", "the", "a", "and",
                  "doctor", "take", "give", "start"}
DURATION_WORDS = {"days", "day", "weeks", "week", "months", "month", "years", "year", "times", "hours", "hour",
                  "minutes", "દિવસ", "અઠવાડિયા", "મહિના", "મહિનો", "વર્ષ", "વરસ", "વાર", "రోజులు", "రోజు", "వారాలు",
                  "నెలలు", "నెల", "సంవత్సరాలు", "సార్లు"}


def is_duration(word: str) -> bool:
    lat = re.match(r"[A-Za-z]+", word)
    return (lat is not None and lat.group().lower() in DURATION_WORDS) or word in DURATION_WORDS or \
        any(word.startswith(d) for d in DURATION_WORDS if not d.isascii())


UNIT_ABBR = {"kg", "mg", "ml", "%", "cm", "mm", "g", "mcg", "L", "IU", "gm"}
UNIT_WORDS = {"milligram": "mg", "milligrams": "mg", "gram": "g", "grams": "g", "kilo": "kg", "kilos": "kg",
              "kilogram": "kg", "kilograms": "kg", "percent": "%", "millilitre": "ml", "milliliter": "ml",
              "millilitres": "ml", "milliliters": "ml", "centimetre": "cm", "centimeter": "cm", "centimetres": "cm",
              "centimeters": "cm", "millimetre": "mm", "millimeter": "mm", "millimetres": "mm", "millimeters": "mm",
              "microgram": "mcg", "micrograms": "mcg"}
UNIT_SPOKEN = {"mg": ("m g", "milligram", "milligrams"), "ml": ("m l", "millilitre", "milliliter"),
               "mcg": ("m c g", "microgram", "micrograms")}
VITAL_WORDS = {"pulse", "heart rate", "weight", "saturation", "oxygen", "temperature", "hemoglobin", "haemoglobin",
               "sugar", "ferritin", "creatinine", "tsh", "spo2", "વજન", "તાવ", "బరువు", "జ్వరం"}
VITAL_LINKS = ["છે", "is", "was", "of", "around", "about", "ఉంది", "ఉన్నది"]

ROMAN_RX = r"(?:XII|XI|IX|X|VIII|VII|VI|IV|V|III|II|I)"
_ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10, "XI": 11,
          "XII": 12}


def roman(s: str) -> int | None:
    return _ROMAN.get(s)
