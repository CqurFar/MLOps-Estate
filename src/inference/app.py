import os
from typing import Any, Dict, Self

import mlflow
from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from .schemas import Apartment

# Initialize the FastAPI application
app = FastAPI()

# Initialize Prometheus endpoint
Instrumentator().instrument(app).expose(app)


# Create a class to store the deployed model & use it for prediction
class Model:
    def __init__(self: Self, model_name: str, alias: str) -> Self:
        """
        To initialize the model
        model_name: Name of the model in registry
        alias: Alias of the model
        """
        # Load the model from Registry
        self.model = mlflow.pyfunc.load_model(f'models:/{model_name}@{alias}')

    def predict(self: Self, data: Dict[str, Any]) -> float:
        """
        To use the loaded model to make predictions on the data
        data: Dict from validated JSON to perform predictions
        """
        prediction = self.model.predict(data)
        return prediction


# Fetch a model by alias from registry
model = Model('lgbm-improved', 'champion')


# Create the POST endpoint with path '/invocations'
@app.post('/invocations')
async def predict_apartment_price(item: Apartment) -> int:
    item_dict = item.model_dump()
    price_rub = model.predict(item_dict).astype(int)
    return price_rub


# Check if the environment variables for AWS and MLflow are available.
# If not, exit the program
if (
    os.getenv('AWS_ACCESS_KEY_ID') is None
    or os.getenv('AWS_SECRET_ACCESS_KEY') is None
    or os.getenv('MLFLOW_TRACKING_URI') is None
    or os.getenv('MLFLOW_S3_ENDPOINT_URL') is None
):
    exit(1)
