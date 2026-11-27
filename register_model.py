import mlflow
from mlflow import MlflowClient

EXPERIMENT_NAME = "heart-failure-classification"
MODEL_NAME = "heart-failure-classifier"

mlflow.set_tracking_uri("sqlite:///mlflow.db")
client = MlflowClient()

experiment = client.get_experiment_by_name(EXPERIMENT_NAME)
if experiment is None:
    raise SystemExit("Experiment not found. Run train_mlflow.py first.")
exp_id = experiment.experiment_id

baseline = client.search_runs(
    [exp_id],
    filter_string="tags.mlflow.runName = 'rf_baseline'",
    order_by=["attributes.start_time DESC"],
    max_results=1,
)[0]

best = client.search_runs(
    [exp_id], order_by=["metrics.cv_f1_mean DESC"], max_results=1
)[0]


def register(run, description):
    """Register the model of a run as a new version (skip if already registered)."""
    existing = [
        v for v in client.search_model_versions(f"name='{MODEL_NAME}'")
        if v.run_id == run.info.run_id
    ]
    if existing:
        return existing[0]
    version = mlflow.register_model(f"runs:/{run.info.run_id}/model", MODEL_NAME)
    client.update_model_version(MODEL_NAME, version.version, description=description)
    return version


def describe(run):
    m = run.data.metrics
    return (f"run {run.info.run_name}: accuracy={m['accuracy']:.3f}, "
            f"f1_score={m['f1_score']:.3f}, cv_f1_mean={m['cv_f1_mean']:.3f}")


v_base = register(baseline, "Baseline (Practical Task 6 configuration). " + describe(baseline))
client.set_registered_model_alias(MODEL_NAME, "baseline", v_base.version)

v_best = register(best, "Best by cross-validated F1. " + describe(best))
client.set_registered_model_alias(MODEL_NAME, "champion", v_best.version)

client.update_registered_model(
    MODEL_NAME,
    description="Heart failure death-event classifier trained on 11 clinical features.",
)

print(f"Registered model: {MODEL_NAME}")
for v in sorted(client.search_model_versions(f"name='{MODEL_NAME}'"), key=lambda x: int(x.version)):
    print(f"  version {v.version}: {v.description}")
print(f"Alias 'baseline' -> version {v_base.version}")
print(f"Alias 'champion' -> version {v_best.version}")
