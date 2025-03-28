rule all:
    input:
        "src/data/clean_data.py",
        "src/data/select_region.py",
        "src/features/add_features.py",
        "src/models/prepare_datasets.py",
        "src/models/parameters_tuning.py",
        "src/models/train.py",
        "src/models/evaluate.py",
        "reports/scores.csv"

# DAG
rule evaluate:
    input:
        "data/processed/train.csv",
        "data/processed/test.csv",
        "data/processed/oot.csv",
        "models/model.txt"
    output:
        "reports/scores.csv"
    shell:
        "python -m src.models.evaluate {input} {output}"

rule train:
    input:
        "data/processed/train.csv",
        "data/processed/test.csv",
        "models/best_params.yaml"
    output:
        "models/model.txt"
    shell:
        "python -m src.models.train {input} {output}"

rule parameters_tuning:
    input:
        "data/processed/train.csv"
    output:
        "models/best_params.yaml"
    shell:
        "python -m src.models.parameters_tuning {input} {output}"

rule prepare_datasets:
    input:
        "data/processed/data_featured.csv"
    output:
        "data/processed/train.csv",
        "data/processed/test.csv",
        "data/processed/oot.csv"
    shell:
        "python -m src.models.prepare_datasets {input} {output}"

rule add_features:
    input:
        "data/interim/data_cleaned.csv"
    output:
        "data/processed/data_featured.csv"
    shell:
        "python -m src.features.add_features {input} {output}"

rule clean_data:
    input:
        "data/interim/data_regional.csv"
    output:
        "data/interim/data_cleaned.csv"
    shell:
        "python -m src.data.clean_data {input} {output}"

rule select_region:
    input:
        "data/raw/all_v2.csv"
    output:
        "data/interim/data_regional.csv"
    shell:
        "python -m src.data.select_region {input} {output} 2843" # Krasnodar
