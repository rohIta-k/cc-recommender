"""
collab_model.py — Collaborative Filtering Engine
=====================================================================
Finds nearest neighbors based on user spend profiles, archetype tags, 
and income boundaries using dimension-locked arrays.
"""

from __future__ import annotations
import numpy as np
import pandas as pd
import preprocess as prep

class CollaborativeRecommender:
    def __init__(self, users_df: pd.DataFrame):
        self.users_df = users_df.copy()
        self._prepare_peer_matrix()

    @staticmethod
    def _safe_normalize(matrix: np.ndarray) -> np.ndarray:
        matrix = np.asarray(matrix, dtype=float)
        matrix = np.nan_to_num(matrix, nan=0.0, posinf=0.0, neginf=0.0)

        if matrix.ndim == 1:
            norm = np.linalg.norm(matrix)
            if norm == 0.0:
                return matrix
            return matrix / norm

        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        norms = np.where(norms == 0.0, 1.0, norms)
        return matrix / norms

    def _prepare_peer_matrix(self) -> None:
        # Dynamically map from provided users.csv pct columns
        pct_cols = [f"pct_{cat}" for cat in prep.SPEND_CATEGORIES]
        pct_matrix = self.users_df[pct_cols].values/100.0

        incomes = self.users_df["annual_income"].values.reshape(-1, 1)
        min_inc, max_inc = incomes.min(), incomes.max()
        norm_incomes = (incomes - min_inc) / (max_inc - min_inc) if max_inc > min_inc else np.zeros_like(incomes)

        self.users_df["archetype_clean"] = self.users_df["archetype"].astype(str).str.strip().str.lower()
        self.archetypes_mapped = sorted(self.users_df["archetype_clean"].unique())
        
        archetype_matrix = np.zeros((len(self.users_df), len(self.archetypes_mapped)))
        for i, arch in enumerate(self.users_df["archetype_clean"]):
            archetype_matrix[i, self.archetypes_mapped.index(arch)] = 1.0

        self.feature_matrix = np.nan_to_num(
            np.hstack([pct_matrix, norm_incomes, archetype_matrix]),
            nan=0.0,
            posinf=0.0,
            neginf=0.0,
        )
        self.normalized_feature_matrix = self._safe_normalize(self.feature_matrix)

    def get_collaborative_scores(self, spend_dict: dict[str, float], user_profile: dict) -> pd.DataFrame:
        if self.users_df.empty:
            return pd.DataFrame(columns=["card_name", "collaborative_score"])

        raw_spend = np.array([float(spend_dict.get(cat, 0.0)) for cat in prep.SPEND_CATEGORIES])
        total_spend = raw_spend.sum()
        pct_vec = raw_spend / total_spend if total_spend > 0 else np.zeros_like(raw_spend)

        user_inc = float(user_profile.get("annual_income", 500000))
        hist_incomes = self.users_df["annual_income"].values
        min_inc, max_inc = hist_incomes.min(), hist_incomes.max()
        norm_inc = (user_inc - min_inc) / (max_inc - min_inc) if max_inc > min_inc else 0.0

        user_arch = str(user_profile.get("archetype", "generic")).strip().lower()
        arch_vec = np.zeros(len(self.archetypes_mapped))
        if user_arch in self.archetypes_mapped:
            arch_vec[self.archetypes_mapped.index(user_arch)] = 1.0

        # Mathematical Correction: Explicitly flatten into 1D structural blocks before horizontal stacking
        target_vector = np.concatenate([
            pct_vec.flatten(), 
            np.array([norm_inc]), 
            arch_vec.flatten()
        ])
        target_vector = np.nan_to_num(target_vector, nan=0.0, posinf=0.0, neginf=0.0)
        target_vector = self._safe_normalize(target_vector)

        similarities = np.sum(self.normalized_feature_matrix * target_vector, axis=1)
        similarities = np.nan_to_num(similarities, nan=0.0, posinf=0.0, neginf=0.0)
        n_neighbors = min(10, len(similarities))
        top_indices = np.argsort(similarities)[::-1][:n_neighbors]
        
        card_affinity_map: dict[str, float] = {}
        for idx in top_indices:
            preferred_card = self.users_df.iloc[idx].get("preferred_card")
            if pd.isna(preferred_card) or str(preferred_card).strip() == "":
                continue
            card_name = str(preferred_card).strip()
            similarity = float(similarities[idx])
            if similarity <= 0.0:
                continue
            card_affinity_map[card_name] = card_affinity_map.get(card_name, 0.0) + similarity

        if not card_affinity_map:
            return pd.DataFrame(columns=["card_name", "collaborative_score"])

        collab_df = pd.DataFrame(list(card_affinity_map.items()), columns=["card_name", "weight"])
        collab_df["collaborative_score"] = round(collab_df["weight"] / collab_df["weight"].max(), 4)
        return collab_df.drop(columns=["weight"])