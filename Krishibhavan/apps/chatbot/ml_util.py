import joblib
import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model = joblib.load(os.path.join(BASE_DIR, "ml-models/crop-disease-model.pkl"))
encoder = joblib.load(os.path.join(BASE_DIR, "ml-models/disease-encoder.pkl"))
model_columns = joblib.load(os.path.join(BASE_DIR, "ml-models/model-columns.pkl"))

from .disease_informations import DISEASE_SOLUTIONS

def predict_disease(input_dict):
    df = pd.DataFrame([input_dict])
    df = pd.get_dummies(df)

    for col in model_columns:
        if col not in df.columns:
            df[col] = 0

    df = df[model_columns]

    prediction = model.predict(df)
    probabilities = model.predict_proba(df)

    disease_name = encoder.inverse_transform(prediction)[0]
    confidence = max(probabilities[0]) * 100

    solution = DISEASE_SOLUTIONS.get(disease_name, {})

    return {
        "disease": disease_name,
        "confidence": round(confidence, 2),

        "category": solution.get("category", "അറിയില്ല"),
        "severity": solution.get("severity", "അറിയില്ല"),

        "action": solution.get("action", "കൃഷി ഓഫീസറെ സമീപിക്കുക."),
        "precaution": solution.get("precaution", "നിയമിത നിരീക്ഷണം നടത്തുക."),

        "organic_solution": solution.get("organic_solution", "ജൈവ പരിഹാരം ലഭ്യമല്ല."),
        "chemical_solution": solution.get("chemical_solution", "രാസപരിഹാരം ലഭ്യമല്ല.")
    }