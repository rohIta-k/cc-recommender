"""
content_model.py — Content Engine
=====================================================================
Evaluates vector-space card attributes matching user affinity markers.
"""

from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import preprocess as prep

def content_score(user_vector: np.ndarray, card_matrix: np.ndarray) -> np.ndarray:
    if user_vector.ndim == 1:
        user_vector = user_vector.reshape(1, -1)
    
    # Mathematical Correction: Safe protection against orthogonal or unit length zero divisions
    card_norms = np.linalg.norm(card_matrix, axis=1, keepdims=True)
    user_norm = np.linalg.norm(user_vector)
    
    if user_norm == 0 or np.any(card_norms == 0):
        return np.zeros(card_matrix.shape[0])
    
    return cosine_similarity(user_vector, card_matrix).flatten()

def generate_recommendations(cards_df: pd.DataFrame, spend_dict: dict[str, float], user_profile: dict | None = None) -> pd.DataFrame:
    if user_profile is None:
        user_profile = {}

    eligible_df = prep.filter_eligible_cards(
        cards_df=cards_df,
        annual_income=user_profile.get("annual_income", 0),
        credit_score=user_profile.get("credit_score", 750),
        employment_type=user_profile.get("employment_type", "salaried"),
        age=user_profile.get("age", 30),
        include_invite_only=user_profile.get("include_invite_only", False)
    )

    if eligible_df.empty:
        return pd.DataFrame()

    card_matrix, feature_names, card_names = prep.build_card_feature_matrix(eligible_df)
    user_vector = prep.build_user_vector(spend_dict)
    cosine_scores = content_score(user_vector, card_matrix)

    compiled_records = []
    for idx, row in eligible_df.iterrows():
        financials = prep.compute_effective_reward(spend_dict=spend_dict, card_row=row, user_profile=user_profile)
        matrix_idx = np.where(card_names == row["card_name"])[0][0]
        
        compiled_records.append({
            "card_name": row["card_name"],
            "cosine_score": round(float(cosine_scores[matrix_idx]), 4),
            "realized_net_benefit_inr": financials["net_benefit_inr"],
            "reward_income_inr": financials["reward_income_inr"],
            "perk_income_inr": financials["perk_income_inr"],
            "top_categories": financials["top_categories"]
        })

    return pd.DataFrame(compiled_records)