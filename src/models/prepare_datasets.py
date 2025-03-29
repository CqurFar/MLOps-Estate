from typing import List

import click
import pandas as pd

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
@click.argument('input_filepath', type=click.Path(exists=True))
@click.argument('output_file_paths', type=click.Path(), nargs=3)
def prepare_datasets(input_filepath: str, output_file_paths: List[str]) -> None:
    df = pd.read_csv(input_filepath)
    df = df[FEATURES]
    df = df.drop_duplicates(subset=['geo_lat', 'geo_lon', 'level', 'area'], keep='last')

    # Out of time to check stability
    oot = df[(df['year'] >= 2021) & (df['month'] >= 3)].copy()
    df = df.drop(oot.index)

    # Train test split
    train = df.sample(frac=0.75, random_state=200)
    test = df.drop(train.index)

    train.to_csv(output_file_paths[0], index=False)
    test.to_csv(output_file_paths[1], index=False)
    oot.to_csv(output_file_paths[2], index=False)


if __name__ == '__main__':
    prepare_datasets()
