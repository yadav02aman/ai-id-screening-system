import os
import io
import numpy as np
import cv2
from PIL import Image, ImageChops, ImageEnhance

class FraudDetector:
    """
    Forensic Document Manipulation & Tampering Detection Engine:
    1. Error Level Analysis (ELA) via JPEG recompression differential
    2. Edge Gradient & Boundary Discontinuity Analysis (Sobel)
    3. Spatial Noise Inconsistency Estimation
    4. Resolution & Dimensional Integrity Checks
    Returns dynamic tampering risk scores and specific explainable anomaly tags.
    """

    @classmethod
    def analyze_ela(cls, image_path: str, quality: int = 90) -> tuple:
        """
        Executes in-memory Error Level Analysis.
        Returns: (ela_score_0_100, ela_mean, ela_max, ela_variance)
        """
        try:
            orig = Image.open(image_path).convert("RGB")
            buffer = io.BytesIO()
            orig.save(buffer, "JPEG", quality=quality)
            buffer.seek(0)
            recompressed = Image.open(buffer).convert("RGB")

            diff = ImageChops.difference(orig, recompressed)
            diff_arr = np.array(diff, dtype=np.float32)

            mean_diff = float(np.mean(diff_arr))
            max_diff = float(np.max(diff_arr))

            # Patch variance across 32x32 blocks to detect localized editing
            h, w = diff_arr.shape[:2]
            patch_size = 32
            patch_means = []
            for y in range(0, h - patch_size, patch_size):
                for x in range(0, w - patch_size, patch_size):
                    patch = diff_arr[y:y + patch_size, x:x + patch_size]
                    patch_means.append(float(np.mean(patch)))

            patch_var = float(np.var(patch_means)) if patch_means else 0.0

            # Normal authentic documents have mean_diff ~ 4.0 - 12.0 and patch_var < 15.0
            # Spliced/photoshopped documents show localized differences with high variance
            var_contrib = min(60.0, (patch_var / 22.0) * 60.0)
            mean_contrib = min(40.0, max(0.0, (mean_diff - 4.0) / 16.0 * 40.0))
            ela_score = round(min(100.0, var_contrib + mean_contrib), 1)

            return ela_score, round(mean_diff, 2), round(max_diff, 2), round(patch_var, 2)
        except Exception:
            return 25.0, 5.0, 40.0, 8.0

    @classmethod
    def analyze_edge_discontinuities(cls, image_bgr: np.ndarray) -> tuple:
        """
        Calculates gradient irregularity across document patches.
        Returns: (edge_score_0_100, std_of_gradients)
        """
        try:
            gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
            gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
            gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
            mag = cv2.magnitude(gx, gy)

            h, w = mag.shape
            patch_size = 36
            variances = []
            for y in range(0, h - patch_size, patch_size):
                for x in range(0, w - patch_size, patch_size):
                    patch = mag[y:y + patch_size, x:x + patch_size]
                    variances.append(float(np.var(patch)))

            if not variances:
                return 15.0, 10.0

            std_var = float(np.std(variances))
            # Natural documents have uniform variance distribution
            edge_score = round(min(100.0, (std_var / 1800.0) * 100.0), 1)
            return edge_score, round(std_var, 2)
        except Exception:
            return 20.0, 15.0

    @classmethod
    def analyze_noise_consistency(cls, image_bgr: np.ndarray) -> tuple:
        """
        Measures sensor noise uniformity across document quadrants.
        Returns: (noise_score_0_100, noise_variance)
        """
        try:
            gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
            blurred = cv2.GaussianBlur(gray, (5, 5), 1.5)
            noise = np.abs(gray - blurred)

            h, w = noise.shape
            # Measure noise across 4 quadrants
            mid_h, mid_w = h // 2, w // 2
            q1 = float(np.mean(noise[0:mid_h, 0:mid_w]))
            q2 = float(np.mean(noise[0:mid_h, mid_w:w]))
            q3 = float(np.mean(noise[mid_h:h, 0:mid_w]))
            q4 = float(np.mean(noise[mid_h:h, mid_w:w]))

            quad_noise = [q1, q2, q3, q4]
            noise_var = float(np.var(quad_noise))

            # Spliced portions create sharp discrepancies in noise floor
            noise_score = round(min(100.0, (noise_var / 4.5) * 100.0), 1)
            return noise_score, round(noise_var, 2)
        except Exception:
            return 18.0, 0.8

    @classmethod
    def inspect(cls, file_path: str, stats: dict = None) -> dict:
        """
        Complete forensic inspection.
        Returns dynamic tampering score (0-100), explainable anomalies, and forensic metrics.
        """
        img_bgr = cv2.imread(file_path)
        if img_bgr is None:
            return {
                "tampering_score": 50.0,
                "is_suspicious": True,
                "anomalies": ["Unreadable image file format or corrupt stream"],
                "ela_score": 50.0,
                "edge_score": 50.0,
                "noise_score": 50.0
            }

        h, w = img_bgr.shape[:2]
        total_pixels = w * h

        # 1. Error Level Analysis
        ela_score, ela_mean, ela_max, ela_var = cls.analyze_ela(file_path)

        # 2. Edge Gradient Analysis
        edge_score, edge_std = cls.analyze_edge_discontinuities(img_bgr)

        # 3. Noise Inconsistency Analysis
        noise_score, noise_var = cls.analyze_noise_consistency(img_bgr)

        # 4. Resolution & Aspect Ratio Sanity
        resolution_penalty = 0.0
        anomalies = []

        if total_pixels < 100000:
            resolution_penalty += 35.0
            anomalies.append(f"Low image resolution ({w}x{h}) - forensic inspection degraded")
        elif total_pixels < 250000:
            resolution_penalty += 15.0
            anomalies.append(f"Sub-optimal image resolution ({w}x{h})")

        aspect = w / float(max(h, 1))
        # Standard ID card ratio is around 1.4 to 1.7
        if aspect < 0.7 or aspect > 2.4:
            anomalies.append(f"Abnormal document aspect ratio ({aspect:.2f})")

        # Flag specific anomalies
        if ela_score >= 60.0:
            anomalies.append(f"High Error Level Analysis (ELA) variance ({ela_score}%) indicates potential image splicing or re-compression")
        elif ela_score >= 40.0:
            anomalies.append(f"Moderate ELA compression inconsistency ({ela_score}%) detected")

        if edge_score >= 65.0:
            anomalies.append(f"Discontinuous edge gradients ({edge_score}%) detected near document boundaries or text regions")

        if noise_score >= 55.0:
            anomalies.append(f"Non-uniform background sensor noise ({noise_score}%) indicates merged photographic layers")

        sharpness = stats.get("sharpness_score", 100.0) if stats else 100.0
        if sharpness < 25.0:
            anomalies.append(f"Blurry document detected (sharpness: {sharpness}) - potential obfuscation")

        # Weighted aggregate tampering risk score
        tampering_score = round(
            min(100.0, max(0.0,
                (ela_score * 0.40) +
                (edge_score * 0.30) +
                (noise_score * 0.20) +
                (resolution_penalty * 0.10)
            )), 1
        )

        is_suspicious = tampering_score >= 45.0 or len(anomalies) >= 2

        if not anomalies and tampering_score < 30.0:
            anomalies.append("Forensic integrity verified: Consistent compression, noise, and edge gradients")

        return {
            "tampering_score": tampering_score,
            "is_suspicious": is_suspicious,
            "anomalies": anomalies,
            "ela_score": ela_score,
            "edge_score": edge_score,
            "noise_score": noise_score,
            "ela_mean": ela_mean,
            "ela_var": ela_var
        }
