"""
Quality evaluation for generated images.
Evaluates composition, color harmony, sharpness, and aesthetic quality.
Returns scores 0.0-1.0 for each metric.
"""

import cv2
import numpy as np
from PIL import Image
from typing import Dict, Tuple, List


class QualityEvaluator:
    """Evaluate image quality across multiple metrics."""

    # Thresholds for acceptable quality (0.0-1.0)
    THRESHOLDS = {
        "composition": 0.4,      # Edge density balance
        "color_harmony": 0.3,   # HSV saturation variance
        "sharpness": 0.4,       # Laplacian variance
        "detail_consistency": 0.5, # Regional sharpness variance
        "overall": 0.35,        # Combined score
    }

    def __init__(self):
        pass

    def evaluate(self, image_path: str) -> Dict[str, float]:
        """
        Evaluate image quality and return scores.

        Args:
            image_path: Path to image file

        Returns:
            Dictionary of metric scores (0.0-1.0)
        """
        try:
            # Load image
            img = Image.open(image_path).convert("RGB")
            img_array = np.array(img)

            # Evaluate metrics
            composition = self._evaluate_composition(img_array)
            color_harmony = self._evaluate_color_harmony(img_array)
            sharpness = self._evaluate_sharpness(img_array)
            detail_consistency = self._evaluate_detail_consistency(img_array)

            # Overall score (weighted average)
            overall = (
                composition * 0.35 +
                color_harmony * 0.25 +
                sharpness * 0.20 +
                detail_consistency * 0.20
            )

            return {
                "composition": round(composition, 3),
                "color_harmony": round(color_harmony, 3),
                "sharpness": round(sharpness, 3),
                "detail_consistency": round(detail_consistency, 3),
                "overall": round(overall, 3),
            }

        except Exception as e:
            print(f"Quality evaluation failed: {e}")
            # Return neutral scores on failure
            return {
                "composition": 0.5,
                "color_harmony": 0.5,
                "sharpness": 0.5,
                "detail_consistency": 0.5,
                "overall": 0.5,
            }

    def meets_thresholds(self, scores: Dict[str, float]) -> bool:
        """Check if all scores meet minimum thresholds."""
        for metric, threshold in self.THRESHOLDS.items():
            if metric == "overall":
                continue
            if scores[metric] < threshold:
                return False
        return scores["overall"] >= self.THRESHOLDS["overall"]

    def get_weak_metrics(self, scores: Dict[str, float]) -> List[str]:
        """Get list of metrics below threshold."""
        weak = []
        for metric, threshold in self.THRESHOLDS.items():
            if metric == "overall":
                continue
            if scores[metric] < threshold:
                weak.append(metric)
        return weak

    def _evaluate_composition(self, img_array: np.ndarray) -> float:
        """
        Evaluate composition via edge density balance.
        Good composition tends to have balanced edge density across regions.
        """
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

            # Detect edges
            edges = cv2.Canny(gray, 50, 150)

            # Divide image into 3x3 grid
            h, w = edges.shape
            cell_h, cell_w = h // 3, w // 3

            # Count edge pixels per cell
            edge_counts = []
            for i in range(3):
                for j in range(3):
                    cell = edges[i*cell_h:(i+1)*cell_h, j*cell_w:(j+1)*cell_w]
                    edge_counts.append(np.count_nonzero(cell))

            # Calculate coefficient of variation (lower = more balanced = better)
            mean_edges = np.mean(edge_counts)
            std_edges = np.std(edge_counts)

            if mean_edges == 0:
                return 0.5

            cv_score = std_edges / mean_edges

            # Inverse: lower variation = higher score
            # Map CV from ~0-2 to 0-1 score
            score = max(0.0, 1.0 - cv_score * 0.5)
            return min(1.0, score)

        except Exception:
            return 0.5

    def _evaluate_color_harmony(self, img_array: np.ndarray) -> float:
        """
        Evaluate color harmony via HSV saturation and value distribution.
        Good harmony tends to have controlled saturation variance.
        """
        try:
            # Convert to HSV
            hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)

            # Analyze saturation channel
            saturation = hsv[:, :, 1].astype(float) / 255.0

            # Score based on saturation distribution
            # Very low variance = flat/monotonous, very high = chaotic
            sat_mean = np.mean(saturation)
            sat_std = np.std(saturation)

            # Ideal saturation: moderate mean, moderate variance
            # Penalize extremes
            mean_score = 1.0 - abs(sat_mean - 0.5) * 2.0  # Penalize if too low or too high
            std_score = 1.0 - abs(sat_std - 0.2) * 3.0    # Ideal std around 0.2

            score = (mean_score + std_score) / 2.0
            return max(0.0, min(1.0, score))

        except Exception:
            return 0.5

    def _evaluate_sharpness(self, img_array: np.ndarray) -> float:
        """
        Evaluate sharpness via Laplacian variance.
        Higher Laplacian variance = sharper image.
        """
        try:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

            # Laplacian variance (measure of sharpness)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()

            # Map to 0-1 score
            # Typical Laplacian variance: 100-5000 for sharp images, <50 for blurry
            # Use log scale to handle wide range
            if laplacian_var <= 0:
                return 0.0

            log_var = np.log10(laplacian_var)

            # Map log10 from ~1-4 to 0-1
            score = max(0.0, min(1.0, (log_var - 1.0) / 3.0))
            return score

        except Exception:
            return 0.5

    def _evaluate_detail_consistency(self, img_array: np.ndarray) -> float:
        """
        Evaluate detail consistency across image regions.
        Good images have consistent detail levels throughout.
        """
        try:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

            # Divide into 2x2 grid
            h, w = gray.shape
            cell_h, cell_w = h // 2, w // 2

            # Calculate Laplacian variance per region
            region_scores = []
            for i in range(2):
                for j in range(2):
                    region = gray[i*cell_h:(i+1)*cell_h, j*cell_w:(j+1)*cell_w]
                    lap_var = cv2.Laplacian(region, cv2.CV_64F).var()
                    region_scores.append(lap_var)

            # Check consistency (coefficient of variation)
            mean_score = np.mean(region_scores)
            std_score = np.std(region_scores)

            if mean_score == 0:
                return 0.5

            cv_score = std_score / mean_score

            # Lower CV = more consistent = better
            score = max(0.0, 1.0 - cv_score * 2.0)
            return min(1.0, score)

        except Exception:
            return 0.5


# Global evaluator instance
_evaluator = None


def get_evaluator() -> QualityEvaluator:
    """Get or create global evaluator instance."""
    global _evaluator
    if _evaluator is None:
        _evaluator = QualityEvaluator()
    return _evaluator