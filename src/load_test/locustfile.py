from locust import HttpUser, task, between
import pandas as pd
import random


feature_columns = [
    'geo_lat',
    'geo_lon',
    'building_type',
    'level',
    'levels',
    'area',
    'kitchen_area',
    'object_type',
    'year',
    'month',
    'level_to_levels',
    'area_to_rooms',
]


dataset = (
    pd.read_csv(
        '/mnt/locust/load_test_data.csv',
        delimiter=',',
        usecols=feature_columns,
    )
    .to_dict(orient='records')
)


class ApartmentUser(HttpUser):
    wait_time = between(0.3, 3.0)

    @task(10)
    def prediction(self):
        record = random.choice(dataset).copy()
        self.client.post('/invocations', json=record)
