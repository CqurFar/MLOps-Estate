import click
import pandas as pd
import joblib as jb
from typing import List

from sklearn.metrics import accuracy_score, precision_score, mean_absolute_error, mean_squared_error, make_scorer, confusion_matrix, recall_score, roc_auc_score
import lightgbm as lgb



@click.command()
@click.argument("input_paths", type=click.Path(exists=True), nargs=3)
@click.argument("model_path", type=click.Path())
@click.argument("output_path", type=click.Path())
def evaluate(input_paths: List[str], model_path: str, output_path: str):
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
        'sample': [
            'train',
            'test',
            'oot'
        ],
        'mae': [
            mean_absolute_error(y_train, y_train_pred),
            mean_absolute_error(y_holdout, y_test_pred),
            mean_absolute_error(y_oot, y_oot_pred)
        ], 
        'rmse': [
            mean_squared_error(y_train, y_train_pred),
            mean_squared_error(y_holdout, y_test_pred),
            mean_squared_error(y_oot, y_oot_pred)
        ]
    }
    
    score = pd.DataFrame(
            scores_dict,
            index=['train', 'test', 'oot'],
        )
    score.to_csv(output_path, index=False)



if __name__ == "__main__":
    evaluate()

