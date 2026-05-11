import os
import pandas as pd
import numpy as np
import helix
from catboost import CatBoostRanker, Pool

hlx = helix.Client(local=True)

# 1. Fetch all Tool nodes
raw_tools = hlx.query("GetAllTools")[0]['tools']

# 2. Convert to Pandas DataFrame
df = pd.DataFrame([t for t in raw_tools])
# 3. Feature Engineering for Ranking
# CatBoost works best with categorical strings and numbers.
# We create a dummy 'label' based on our "High-Load" logic for training.
# In a real app, this label would come from user clicks/feedback.
df['relevance'] = (
    (df['stars'] / df['stars'].max()) * 0.4 + 
    (df['maturity_score'] * 0.3) + 
    (df['is_distributed'].astype(int) * 0.3)
).round(2)

# Define feature columns
features = [
    'license', 'slot', 'is_soc2', 'is_gdpr', 'is_free', 
    'stars', 'maturity_score', 'is_distributed', 
    'cloud_native', 'api_paradigm'
]

# Identify categorical columns for CatBoost
cat_features = ['license', 'slot', 'api_paradigm']

# 4. Prepare Training Data
# For ranking, we need a 'group_id' (usually the search query). 
# Since we are training on the whole dataset, we'll treat them as one group for simplicity.
df['group_id'] = 0 

train_pool = Pool(
    data=df[features],
    label=df['relevance'],
    group_id=df['group_id'],
    cat_features=cat_features
)

# 5. Initialize and Train
ranker = CatBoostRanker(
    iterations=500,
    learning_rate=0.1,
    depth=6,
    loss_function='YetiRank', # Optimizes for NDCG
    verbose=100
)

ranker.fit(train_pool)

model_path = os.path.join(
    os.path.dirname(__file__), '..', 'model', 'ranker.cbm')
ranker.save_model(model_path)
print("✓ CatBoost Ranker Trained and Saved.")
