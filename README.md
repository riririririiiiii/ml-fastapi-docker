# Heart Failure Prediction API (FastAPI + Docker)

A machine learning model that predicts the risk of a death event for a heart failure patient, deployed as a REST API with FastAPI and packaged in a Docker container.

## Dataset
Source: [Heart Failure Clinical Data (Kaggle)](https://www.kaggle.com/datasets/andrewmvd/heart-failure-clinical-data), 299 patients: `heart_failure_clinical_records_dataset.csv`.

- Target: `DEATH_EVENT` (1 = death event, 0 = no death event).
- The `time` column (follow-up period) is excluded from the features. It is only known after the observation ends, so it is not available when a new patient is entered into the API.
- 11 features are used: age, anaemia, creatinine_phosphokinase, diabetes, ejection_fraction, high_blood_pressure, platelets, serum_creatinine, serum_sodium, sex, smoking.

## Model

RandomForestClassifier (scikit-learn, 200 trees, `class_weight="balanced"`). The data is split 80/20 with stratification (239 training and 60 test patients). `train.py` prints accuracy and a classification report and saves the trained model to `model.joblib`.

Test results:

| Class | Precision | Recall | F1-score | Support |
|-------|-----------|--------|----------|---------|
| 0 (survived) | 0.80 | 0.78 | 0.79 | 41 |
| 1 (death event) | 0.55 | 0.58 | 0.56 | 19 |

Accuracy: 0.717. The metrics are modest because the dataset is small and the `time` feature is excluded. With only 60 test patients, one prediction changes accuracy by about 1.7 percentage points.

![Training output](screenshots/train_output.png)

## Project structure

```
ml-fastapi-docker/
├── main.py            # FastAPI app
├── train.py           # trains and saves the model
├── model.joblib       # saved model
├── heart_failure_clinical_records_dataset.csv
├── requirements.txt   # Python dependencies
├── Dockerfile         # container instructions
├── .dockerignore
├── .gitignore
├── README.md
└── screenshots/       # screenshots of the checks
```

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Confirms that the API is running |
| POST | `/predict` | Returns a prediction for the given patient data |
| GET | `/docs` | Interactive Swagger documentation |

Example request body for `POST /predict` (binary fields: 1 = yes, 0 = no; `sex`: 1 = male, 0 = female):

```json
{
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
  "smoking": 0
}
```

Example response:

```json
{
  "prediction": 1,
  "result": "high risk of death event",
  "death_probability": 0.97
}
```

## How to run locally

```bash
python -m venv venv
venv\Scripts\activate         
pip install -r requirements.txt
python train.py
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/ and http://127.0.0.1:8000/docs.

Tested with Python 3.12.10

## How to run with Docker

```bash
docker build -t ml-fastapi-app .
docker run -p 8000:8000 ml-fastapi-app
```

Open http://127.0.0.1:8000/ and http://127.0.0.1:8000/docs. The address `0.0.0.0` shown in the container log is not opened in the browser.

If the model is retrained with `train.py`, rebuild the image so that the container uses the new `model.joblib`.

## Screenshots

### Local run (Uvicorn)

Root endpoint:

![Local root](screenshots/local_root.png)

Swagger documentation:

![Local docs](screenshots/local_docs.png)

Prediction (high risk example):

![Local predict](screenshots/local_predict.png)

Prediction (low risk example: age 50, ejection_fraction 38, serum_creatinine 1.0, serum_sodium 140, high_blood_pressure 0):

![Local predict low risk](screenshots/local_predict_low.png)

### Docker

Image build and `docker images`:

![Docker build](screenshots/docker_build.png)

Root endpoint:

![Docker root](screenshots/docker_root.png)

Swagger documentation:

![Docker docs](screenshots/docker_docs.png)

Prediction:

![Docker predict](screenshots/docker_predict.png)

## Disclaimer

This project is for educational purposes only and must not be used for real medical decisions.
