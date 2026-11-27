# Heart Failure Prediction API (FastAPI + Docker + Streamlit + MLflow)

A machine learning model that predicts the risk of a death event for a heart failure patient. The project has two parts:

- **Practical Task 6:** the model is deployed as a REST API with FastAPI and packaged in a Docker container.
- **SIS-3:** a Streamlit frontend for user interaction and MLflow integration for experiment tracking and model registration.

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
├── main.py                # FastAPI app
├── train.py               # trains and saves the model (Practical Task 6)
├── model.joblib           # saved model served by the API
├── streamlit_app.py       # Streamlit frontend (SIS-3)
├── train_mlflow.py        # MLflow experiment tracking (SIS-3)
├── register_model.py      # MLflow Model Registry (SIS-3)
├── mlflow.db              # MLflow tracking and registry database (SQLite)
├── .streamlit/
│   └── config.toml        # Streamlit theme
├── heart_failure_clinical_records_dataset.csv
├── requirements.txt       # dependencies of the API
├── requirements-sis3.txt  # API + Streamlit + MLflow dependencies
├── Dockerfile             # container instructions
├── .dockerignore
├── .gitignore
├── README.md
└── screenshots/           # screenshots of the checks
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

The Docker image contains only the API. The Streamlit app and MLflow run locally and use `requirements-sis3.txt`.

---

# SIS-3: Streamlit frontend and MLflow

SIS-3 extends the deployed API with a user interface and with experiment tracking and model registration.

```bash
pip install -r requirements-sis3.txt
```

## Streamlit frontend

`streamlit_app.py` is a form for the 11 patient features. Age, ejection fraction, serum sodium and serum creatinine can be set with a slider or typed into a number field; the two stay in sync. Pressing **Estimate risk** sends the data to `POST /predict` of the FastAPI service and shows the risk level, the probability of a death event and the entered values. The header shows whether the API is online.

Run (two terminals):

```bash
uvicorn main:app --reload
streamlit run streamlit_app.py
```

Open http://localhost:8501. The API address can be changed with the `API_URL` environment variable (default `http://127.0.0.1:8000`).

Low risk example:

![Streamlit low risk](screenshots/streamlit_low.png)

High risk example:

![Streamlit high risk](screenshots/streamlit_high.png)

## MLflow experiment tracking

`train_mlflow.py` creates the experiment `heart-failure-classification` (SQLite backend `mlflow.db`) and trains five configurations on the same 80/20 split as in `train.py`. Each configuration is one MLflow run that logs:

- **Parameters:** model type, `random_state` and the hyperparameters of the model.
- **Metrics:** accuracy, precision, recall, F1-score, macro F1 on the test set, and mean and standard deviation of F1 in 5-fold stratified cross-validation on the training set (`cv_f1_mean`, `cv_f1_std`).
- **Artifacts:** the trained model (`mlflow.sklearn.log_model`, with an input example) and `classification_report.txt`.

```bash
python train_mlflow.py
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Open http://127.0.0.1:5000.

| Run | Model | Main parameters | Accuracy | F1 (test) | CV F1 mean |
|-----|-------|-----------------|----------|-----------|------------|
| rf_baseline | RandomForest | 200 trees, balanced | 0.717 | 0.564 | 0.603 |
| rf_depth5 | RandomForest | 100 trees, max_depth=5, balanced | 0.700 | 0.550 | 0.630 |
| rf_deep | RandomForest | 300 trees, max_depth=8, min_samples_leaf=3, balanced | 0.717 | 0.605 | 0.608 |
| logreg_scaled | LogisticRegression + StandardScaler | C=1.0, balanced | 0.700 | 0.526 | 0.669 |
| gboost | GradientBoosting | 100 trees, learning_rate=0.05, max_depth=2 | 0.717 | 0.414 | 0.482 |

F1 is for the positive class (death event). The test set has only 60 patients, so differences of a few points are within noise. The best configuration is chosen by cross-validated F1 on the training set, not by the test set.

Experiment with all runs:

![MLflow experiment](screenshots/mlflow_experiment.png)

Comparison of the runs:

![MLflow compare plot](screenshots/mlflow_compare_plot.png)

![MLflow compare params](screenshots/mlflow_compare_params.png)

One run with its parameters and metrics:

![MLflow run](screenshots/mlflow_run.png)

Logged model artifacts:

![MLflow artifacts](screenshots/mlflow_artifacts.png)

## MLflow Model Registry

`register_model.py` registers the models in the MLflow Model Registry under the name `heart-failure-classifier`:

| Version | Alias | Run | Description |
|---------|-------|-----|-------------|
| 1 | `baseline` | rf_baseline | Practical Task 6 configuration |
| 2 | `champion` | logreg_scaled | Best by cross-validated F1 (0.669) |

```bash
python register_model.py
```

The script can be run again safely: a run that is already registered is not registered twice.

A registered model can be loaded by alias, for example `mlflow.sklearn.load_model("models:/heart-failure-classifier@champion")`. The API in `main.py` still serves `model.joblib` (the baseline from `train.py`); the registry is used for versioning and comparison of the models.

Registered model and its versions:

![MLflow registry](screenshots/mlflow_registry.png)

![MLflow versions](screenshots/mlflow_versions.png)

## Screenshots (Practical Task 6)

<details>
<summary>Local run and Docker screenshots</summary>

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

</details>

## Disclaimer

This project is for educational purposes only and must not be used for real medical decisions.