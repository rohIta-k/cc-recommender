"""
recommender.py — Orchestrated Execution Engine
"""
from __future__ import annotations
import pandas as pd
import content_model as cm
import collab_model as col
import fusion

def recommend(
    cards_df: pd.DataFrame,
    users_df: pd.DataFrame,
    spend_dict: dict[str, float],
    user_profile: dict,
    alpha: float = 0.7,
    top_n: int = 3
) -> list[dict]:
    content_results = cm.generate_recommendations(cards_df=cards_df, spend_dict=spend_dict, user_profile=user_profile)
    if content_results.empty:
        return {
            "eligible_count": 0,
            "recommendations": []
        }

    eligible_count = len(content_results)

    collab_engine = col.CollaborativeRecommender(users_df)
    collab_results = collab_engine.get_collaborative_scores(spend_dict=spend_dict, user_profile=user_profile)
    
    fused_results = fusion.fuse_scores(content_df=content_results, collab_scores=collab_results, alpha=alpha)

    # Take all rows if top_n is set to -1 (useful for global comparison tables)
    target_rows = fused_results if top_n == -1 else fused_results.head(top_n)
    
    final_payload = []

    for _, row in target_rows.iterrows():
        card_name = row["card_name"]
        matching_rows=cards_df[cards_df["card_name"] == card_name]
        if matching_rows.empty:
            continue
        card_meta = matching_rows.iloc[0]
        
        has_collab_boost = False
        if not collab_results.empty:
            has_collab_boost = card_name in collab_results["card_name"].values
            
        features = []

        if card_meta.get("lounge_value_monthly_inr", 0) > 0:
            features.append("Airport Lounge Access")

        if card_meta.get("dining_benefit_monthly_inr", 0) > 0:
            features.append("Dining Rewards")

        if card_meta.get("movie_benefit_monthly_inr", 0) > 0:
            features.append("Movie Benefits")

        if card_meta.get("golf_benefit_monthly_inr", 0) > 0:
            features.append("Golf Privileges")

        if card_meta.get("forex_markup", 99) <= 2:
            features.append("Low Forex Markup")

        if card_meta.get("annual_fee", 1) == 0:
            features.append("Lifetime Free")

        if card_meta.get("fuel_waiver_monthly_cap_inr", 0) > 0:
            features.append("Fuel Surcharge Waiver")

        features = features[:3]
        
        match_score = round(
            float(row["final_score"]) * 100
        )
        
        card_payload = {
            # Basic Info
            "card_name": card_name,
            "bank": card_meta.get(
                "bank",
                "Unknown Bank"
            ),

            # Scores
            "match_score": match_score,
            "cosine_score": round(
                float(row["cosine_score"]),
                4
            ),
            "collaborative_score": round(
                float(
                    row.get(
                        "collaborative_score",
                        0.0
                    )
                ),
                4
            ),
            "final_fused_score": round(
                float(row["final_score"]),
                4
            ),

            # Financial Metrics
            "annual_reward_inr": float(
                row["reward_income_inr"]
            ),
            "perk_income_inr": float(
                row["perk_income_inr"]
            ),
            "annual_fee": float(
                card_meta["annual_fee"]
            ),
            "net_benefit_inr": float(
                row["realized_net_benefit_inr"]
            ),

            # Recommendation Context
            "top_categories": row["top_categories"],
            "collab_boost": has_collab_boost,
            "features": features,

            # Card Metadata
            "reward_redemption_value": float(
                card_meta.get(
                    "reward_redemption_value",
                    0
                )
            ),
            "forex_markup": float(
                card_meta.get(
                    "forex_markup",
                    0
                )
            ),
            "welcome_bonus": float(
                card_meta.get(
                    "welcome_bonus_inr",
                    0
                )
            ),
            "fuel_waiver_monthly": float(
                card_meta.get(
                    "fuel_waiver_monthly_cap_inr",
                    0
                )
            ),
            "min_income_required": float(
                card_meta.get(
                    "min_income_required",
                    0
                )
            ),
            "credit_score_required": int(
                card_meta.get(
                    "credit_score_min",
                    0
                )
            ),
            "employment_type": str(
                card_meta.get(
                    "employment_type",
                    "any"
                )
            ),
        }


        final_payload.append(card_payload)
        return {
            "eligible_count": eligible_count,
            "recommendations": final_payload
        }