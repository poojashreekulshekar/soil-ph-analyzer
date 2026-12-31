"""
Dataset Loader Module
Loads and preprocesses CSV datasets for the Soil pH Analyser.
Automatically adapts to available columns.
"""

import pandas as pd
import numpy as np
import os
import logging

logger = logging.getLogger(__name__)

# Base directory for datasets
DATASET_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dataset")


class DatasetLoader:
    """Loads, validates, and preprocesses fertilizer and crop datasets."""

    def __init__(self):
        self.fertilizer_df = None
        self.crop_df = None
        self._load_datasets()
        self._validate_and_clean()

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------
    def _load_datasets(self):
        """Load both CSV datasets from the dataset directory."""
        fert_path = os.path.join(DATASET_DIR, "Fertilizer_Prediction.csv")
        crop_path = os.path.join(DATASET_DIR, "crop_data.csv")

        try:
            self.fertilizer_df = pd.read_csv(fert_path)
            logger.info("Fertilizer dataset loaded: %s rows, %s cols",
                        *self.fertilizer_df.shape)
        except FileNotFoundError:
            logger.error("Fertilizer dataset not found at %s", fert_path)
            self.fertilizer_df = pd.DataFrame()

        try:
            self.crop_df = pd.read_csv(crop_path)
            logger.info("Crop dataset loaded: %s rows, %s cols",
                        *self.crop_df.shape)
        except FileNotFoundError:
            logger.error("Crop dataset not found at %s", crop_path)
            self.crop_df = pd.DataFrame()

    # ------------------------------------------------------------------
    # Validation & Cleaning
    # ------------------------------------------------------------------
    def _validate_and_clean(self):
        """Validate datasets and handle missing values."""
        self._clean_fertilizer()
        self._clean_crop()

    def _clean_fertilizer(self):
        """Clean and normalise the fertilizer dataset columns."""
        df = self.fertilizer_df
        if df.empty:
            return

        # Strip whitespace from column names
        df.columns = df.columns.str.strip()

        # Normalise column name variants
        rename_map = {}
        col_lower = {c.lower().strip(): c for c in df.columns}
        for key, expected in [
            ("temparature", "Temparature"),
            ("temperature", "Temparature"),
            ("humidity", "Humidity"),
            ("moisture", "Moisture"),
            ("soil type", "Soil Type"),
            ("crop type", "Crop Type"),
            ("nitrogen", "Nitrogen"),
            ("potassium", "Potassium"),
            ("phosphorous", "Phosphorous"),
            ("phosphorus", "Phosphorous"),
            ("fertilizer name", "Fertilizer Name"),
            ("fertilizer", "Fertilizer Name"),
        ]:
            if key in col_lower and col_lower[key] not in rename_map.values():
                rename_map[col_lower[key]] = expected
        df.rename(columns=rename_map, inplace=True)

        # Fill numeric NaN with median
        num_cols = df.select_dtypes(include=[np.number]).columns
        for col in num_cols:
            if df[col].isnull().any():
                median_val = df[col].median()
                df[col].fillna(median_val, inplace=True)
                logger.info("Filled NaN in %s with median %.2f", col, median_val)

        # Fill categorical NaN with mode
        cat_cols = df.select_dtypes(include=["object"]).columns
        for col in cat_cols:
            if df[col].isnull().any():
                mode_val = df[col].mode()[0]
                df[col].fillna(mode_val, inplace=True)
                logger.info("Filled NaN in %s with mode '%s'", col, mode_val)

        self.fertilizer_df = df

    def _clean_crop(self):
        """Clean and normalise the crop dataset columns."""
        df = self.crop_df
        if df.empty:
            return

        df.columns = df.columns.str.strip()

        # Normalise column names
        rename_map = {}
        col_lower = {c.lower().strip(): c for c in df.columns}
        for key, expected in [
            ("n", "N"), ("p", "P"), ("k", "K"),
            ("temperature", "temperature"),
            ("humidity", "humidity"),
            ("ph", "ph"),
            ("rainfall", "rainfall"),
            ("label", "label"), ("crop", "label"),
        ]:
            if key in col_lower:
                rename_map[col_lower[key]] = expected
        df.rename(columns=rename_map, inplace=True)

        # Fill NaN
        num_cols = df.select_dtypes(include=[np.number]).columns
        for col in num_cols:
            if df[col].isnull().any():
                df[col].fillna(df[col].median(), inplace=True)

        cat_cols = df.select_dtypes(include=["object"]).columns
        for col in cat_cols:
            if df[col].isnull().any():
                df[col].fillna(df[col].mode()[0], inplace=True)

        self.crop_df = df

    # ------------------------------------------------------------------
    # Accessors
    # ------------------------------------------------------------------
    def get_fertilizer_data(self) -> pd.DataFrame:
        return self.fertilizer_df.copy()

    def get_crop_data(self) -> pd.DataFrame:
        return self.crop_df.copy()

    def get_fertilizer_types(self) -> list:
        if self.fertilizer_df.empty:
            return []
        col = self._find_col(self.fertilizer_df, ["Fertilizer Name", "fertilizer"])
        return self.fertilizer_df[col].unique().tolist() if col else []

    def get_crop_types(self) -> list:
        """Return unique crops from the fertilizer dataset."""
        if self.fertilizer_df.empty:
            return []
        col = self._find_col(self.fertilizer_df, ["Crop Type", "crop"])
        return self.fertilizer_df[col].unique().tolist() if col else []

    def get_soil_types(self) -> list:
        if self.fertilizer_df.empty:
            return []
        col = self._find_col(self.fertilizer_df, ["Soil Type", "soil"])
        return self.fertilizer_df[col].unique().tolist() if col else []

    def get_all_crop_names(self) -> list:
        """Return unique crops from the crop dataset (more comprehensive)."""
        if self.crop_df.empty:
            return []
        col = self._find_col(self.crop_df, ["label", "crop"])
        return sorted(self.crop_df[col].unique().tolist()) if col else []

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _find_col(df: pd.DataFrame, candidates: list) -> str | None:
        """Find a column in df matching any candidate name (case-insensitive)."""
        for c in candidates:
            for col in df.columns:
                if col.strip().lower() == c.lower():
                    return col
        return None


# Singleton instance
_loader_instance = None


def get_loader() -> DatasetLoader:
    """Return a singleton DatasetLoader instance."""
    global _loader_instance
    if _loader_instance is None:
        _loader_instance = DatasetLoader()
    return _loader_instance