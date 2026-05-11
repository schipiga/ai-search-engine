import os
import pandas as pd
import numpy as np
import helix
import catboost


hlx = helix.Client(local=True)


def make_dataframe():
    raw_tools = hlx.query("GetAllTools")[0]['tools']
    df = pd.DataFrame(raw_tools)

    df['relevance'] = (
        (df['stars'] / df['stars'].max()) * 0.4 + 
        (df['maturity_score'] * 0.3) + 
        (df['is_distributed'].astype(int) * 0.3)
    ).round(2)

    return df


def train_ranker(df):
    features = [
        'license', 'slot', 'is_soc2', 'is_gdpr', 'is_free', 
        'stars', 'maturity_score', 'is_distributed', 
        'cloud_native', 'api_paradigm'
    ]

    cat_features = ['license', 'slot', 'api_paradigm']
    df['group_id'] = 0 

    train_pool = catboost.Pool(
        data=df[features],
        label=df['relevance'],
        group_id=df['group_id'],
        cat_features=cat_features,
    )

    ranker = catboost.CatBoostRanker(
        iterations=500,
        learning_rate=0.1,
        depth=6,
        loss_function='YetiRank', # NOTE: Optimizes for nDCG
        verbose=100
    )

    ranker.fit(train_pool)

    model_path = os.path.join(
        os.path.dirname(__file__), '..', 'model', 'ranker.cbm')
    ranker.save_model(model_path)


def main():
    df = make_dataframe()
    train_ranker(df)


if __name__ == "__main__":
    main()