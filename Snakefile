rule all:
    input:
        "src/data/clean_data.py",
        "src/data/select_region.py",
        "src/features/add_features.py",
        "data/processed/data_featured.csv"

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
