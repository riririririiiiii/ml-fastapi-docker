import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict

app = FastAPI(title="Heart Failure Prediction API")

model = joblib.load("model.joblib")

FEATURES = [
    "age",
    "anaemia",
    "creatinine_phosphokinase",
    "diabetes",
    "ejection_fraction",
    "high_blood_pressure",
    "platelets",
    "serum_creatinine",
    "serum_sodium",
    "sex",
    "smoking",
]


class PatientData(BaseModel):
    age: float
    anaemia: int
    creatinine_phosphokinase: int
    diabetes: int
    ejection_fraction: int
    high_blood_pressure: int
    platelets: float
    serum_creatinine: float
    serum_sodium: int
    sex: int
    smoking: int

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "age": 75,
                "anaemia": 0,
                "creatinine_phosphokinase": 582,
                "diabetes": 0,
                "ejection_fraction": 20,
                "high_blood_pressure": 1,
                "platelets": 265000,
                "serum_creatinine": 1.9,
                "serum_sodium": 130,
                "sex": 1,
                "smoking": 0,
            }
        }
    )


@app.get("/")
def root():
    return {"message": "ML API is running"}


@app.post("/predict")
def predict(patient: PatientData):
    data = pd.DataFrame([patient.model_dump()], columns=FEATURES)
    prediction = int(model.predict(data)[0])
    probability = float(model.predict_proba(data)[0][1])
    return {
        "prediction": prediction,
        "result": "high risk of death event" if prediction == 1 else "low risk",
        "death_probability": round(probability, 3),
    }
