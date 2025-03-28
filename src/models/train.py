import yaml
import click
import pandas as pd
import joblib as jb
import lightgbm as lgb

from lightgbm import early_stopping

from typing import List
from sklearn.metrics import mean_absolute_error, mean_squared_error



FEATURES = ['price', 'geo_lat', 'geo_lon', 'building_type', 'level', 'levels',
            'area', 'kitchen_area', 'object_type', 'year', 'month',
            'level_to_levels', 'area_to_rooms']


@click.command()
@click.argument("input_paths", type=click.Path(exists=True), nargs=2)
@click.argument("parameters_path", type=click.Path())
@click.argument("output_path", type=click.Path())
def train(input_paths: List[str], parameters_path: str, output_path: str):
    train_df = pd.read_csv(input_paths[0])
    test_df = pd.read_csv(input_paths[1])

    x_train = train_df.drop('price', axis=1)
    y_train = train_df['price']
    x_holdout = test_df.drop('price', axis=1)
    y_holdout = test_df['price']

    lgb_train = lgb.Dataset(x_train, y_train)
    lgb_eval = lgb.Dataset(x_holdout, y_holdout, reference=lgb_train)
    
    with open(parameters_path) as file:
        params = yaml.load(file, Loader=yaml.FullLoader)

    gbm = lgb.train(params,
                    lgb_train,
                    num_boost_round=1000,
                    valid_sets=lgb_eval,
                    callbacks=[early_stopping(100)])
    gbm.save_model(output_path)

if __name__ == "__main__":
    train()

