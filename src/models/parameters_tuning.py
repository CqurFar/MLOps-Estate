import click
import optuna.integration.lightgbm as lgb
import pandas as pd
import yaml
from lightgbm import early_stopping

FEATURES = [
    'price',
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


@click.command()
@click.argument('input_path', type=click.Path(exists=True))
@click.argument('output_path', type=click.Path())
def parameters_tuning(input_path: str, output_path: str) -> None:
    train_df = pd.read_csv(input_path)

    x_train = train_df.drop('price', axis=1)
    y_train = train_df['price']

    lgb_train = lgb.Dataset(x_train, y_train)

    params = {
        'objective': 'regression',
        'metric': 'l1',
        'verbosity': -1,
        'boosting_type': 'gbdt',
        'random_seed': 42,
    }

    tuner = lgb.LightGBMTunerCV(
        params,
        lgb_train,
        nfold=3,
        num_boost_round=2000,
        callbacks=[early_stopping(100)],
        time_budget=60 * 20,
    )

    tuner.run()

    print('Best score:', tuner.best_score)
    print('Best params:', tuner.best_params)

    with open(output_path, 'w+') as file:
        yaml.dump(tuner.best_params, file)


if __name__ == '__main__':
    parameters_tuning()
