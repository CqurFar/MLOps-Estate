import os
from typing import List

import click
import lightgbm as lgb
import mlflow
import pandas as pd
from dotenv import load_dotenv
from mlflow.models.signature import infer_signature
from sklearn.metrics import mean_absolute_error

load_dotenv()
remote_server_uri = os.getenv('MLFLOW_TRACKING_URI')


@click.command()
@click.argument('input_paths', type=click.Path(exists=True), nargs=3)
@click.argument('model_path', type=click.Path())
@click.argument('output_path', type=click.Path())
def evaluate(input_paths: List[str], model_path: str, output_path: str) -> None:
    train_df = pd.read_csv(input_paths[0])
    test_df = pd.read_csv(input_paths[1])
    oot_df = pd.read_csv(input_paths[2])
    model = lgb.Booster(model_file=model_path)

    x_train = train_df.drop('price', axis=1)
    y_train = train_df['price']
    x_holdout = test_df.drop('price', axis=1)
    y_holdout = test_df['price']
    x_oot = oot_df.drop('price', axis=1)
    y_oot = oot_df['price']

    y_train_pred = model.predict(x_train)
    y_test_pred = model.predict(x_holdout)
    y_oot_pred = model.predict(x_oot)

    scores_dict = {
        'train_mae': mean_absolute_error(y_train, y_train_pred),
        'test_mae': mean_absolute_error(y_holdout, y_test_pred),
        'oot_mae': mean_absolute_error(y_oot, y_oot_pred),
    }

    scores = pd.DataFrame(scores_dict, index=[0])
    scores.to_csv(output_path, index=False)

    # Set our tracking server uri for logging
    mlflow.set_tracking_uri(uri=remote_server_uri)

    # Create a new MLflow Experiment
    mlflow.set_experiment('MLOps Real Estate')

    # Start an MLflow run
    with mlflow.start_run():
        # Log the hyperparameters
        mlflow.log_params(model.params)

        # Log the loss metric
        mlflow.log_metrics(scores)

        # Set a tag that we can use to remind ourselves what this run was for
        mlflow.set_tag('Baseline', 'LightGBM', 'Limited tuning')

        # Infer the model signature
        signature = infer_signature(model_input=x_train, model_output=y_train_pred)

        # Log the model
        mlflow.lightgbm.log_model(
            lgb_model=model,
            artifact_path='model',
            registered_model_name='lgbm-baseline',
            signature=signature,
        )


if __name__ == '__main__':
    evaluate()
