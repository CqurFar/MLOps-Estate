import json
import os
from typing import Any, Dict, Self

import mlflow
import numpy as np
import requests
from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
from pydantic import BaseModel, Field

# Initialize the FastAPI application
app = FastAPI()

# Initialize Prometheus endpoint
Instrumentator().instrument(app).expose(app)


# Create a class to validate the model input
class Apartment(BaseModel):
    geo_lat: float = Field(..., ge=0, description='Latitude')
    geo_lon: float = Field(..., ge=0, description='Longitude')
    building_type: int = Field(
        ...,
        ge=0,
        le=5,
        description='Facade type. 0 - Other. 1 - Panel. 2 - Monolithic. 3 - Brick. 4 - Blocky. 5 - Wooden',
    )
    level: int = Field(..., ge=1, description='Apartment floor')
    levels: int = Field(..., ge=1, description='Number of storeys')
    area: float = Field(..., ge=0, description='Total area')
    kitchen_area: float = Field(..., ge=0, description='Kitchen area')
    object_type: int = Field(
        ..., ge=0, le=5, description='Apartment type. 1 - Secondary real estate market; 2 - New building'
    )
    year: int = Field(..., ge=2018, description='Year of publication')
    month: int = Field(..., ge=1, le=12, description='Month of publication')
    level_to_levels: float = Field(..., ge=0, description='Apartment floor in relation to total number of floors')
    area_to_rooms: float = Field(..., ge=0, description='Average size of room in the apartment')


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


# the encoder helps to convert NumPy types in source data to JSON-compatible types
class NumpyEncoder(json.JSONEncoder):
    def default(self, obj):  # noqa: ANN001, ANN101, ANN201
        if isinstance(obj, np.void):
            return None

        if isinstance(obj, (np.generic, np.bool_)):
            return obj.item()

        if isinstance(obj, np.ndarray):
            return obj.tolist()

        return obj


def send_data_row(data: Dict) -> None:
    """
    To send the data item to Evidently service
    data: Data item with features and prediction
    """
    try:
        response = requests.post(
            url='http://92.255.109.54:8085/iterate/real_estate',
            data=json.dumps([data], cls=NumpyEncoder),
            headers={'content-type': 'application/json'},
        )

        if response.status_code == 200:
            print('Success.')

        else:
            print(
                f'Got an error code {response.status_code} for the data chunk. '
                f'Reason: {response.reason}, error text: {response.text}'
            )

    except requests.exceptions.ConnectionError as error:
        print(f'Cannot reach a metrics application, error: {error}, data: {data}')


# Create the POST endpoint with path '/invocations'
@app.post('/invocations')
async def predict_apartment_price(item: Apartment) -> int:
    item_dict = item.model_dump()
    price_rub = model.predict(item_dict).astype(int)

    # Send prediction with features to Evidently
    prediction_dict = item_dict.copy()
    prediction_dict['price'] = price_rub
    send_data_row(prediction_dict)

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
