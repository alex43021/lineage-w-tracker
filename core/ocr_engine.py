import logging
import cv2
import numpy as np
import re
import sys

try:
    import zhconv
except ImportError:
    zhconv = None

logger = logging.getLogger(__name__)

class OCREngine:
    def __init__(self, lang=None):
        self.lang = lang or "zh-Hant"
        self.paddle_ocr = None
        self.current_paddle_lang = None

    @staticmethod
    def get_available_languages():
        """
        Returns a list of supported OCR languages.
        """
        return [
            ("zh-Hant", "繁體中文 (Traditional Chinese)"),
            ("zh-Hans", "简体中文 (Simplified Chinese)"),
            ("en-US", "English (United States)"),
            ("ko-KR", "한국어 (Korean)"),
        ]

    def preprocess_image(self, img, threshold_val=150, scale=1, use_binarization=False, use_yellow_filter=True, for_ocr=True):
        """
        Preprocess the chat screenshot to maximize OCR accuracy:
        1. Pad borders and auto-upscale small crops so glyphs meet minimum OCR height (>= ~24px).
        2. Apply color masking or binarization.
        """
        if img is None:
            return None

        h, w = img.shape[:2]

        # Auto-upscale small crops (e.g. 10-12px game fonts fail at scale=1 in WinOCR/PaddleOCR)
        effective_scale = scale
        if for_ocr:
            if h <= 60:
                effective_scale = max(scale, 4 if use_yellow_filter else 3)
            elif h <= 120:
                effective_scale = max(scale, 2)
            # Pad edges so characters touching crop borders aren't dropped by text detectors
            pad_px = 15 if use_yellow_filter else 10
            pad_mode = cv2.BORDER_CONSTANT if use_yellow_filter else cv2.BORDER_REPLICATE
            img = cv2.copyMakeBorder(img, pad_px, pad_px, pad_px, pad_px, pad_mode, value=(0, 0, 0))
            h, w = img.shape[:2]

        # 1. Resize if scale factor requested
        if effective_scale > 1:
            img = cv2.resize(img, (int(w * effective_scale), int(h * effective_scale)), interpolation=cv2.INTER_CUBIC)

        if use_yellow_filter:
            # Soft yellow-channel extraction: min(R, G) - B isolates bright yellow boss/system text
            # while suppressing transparent backgrounds, white player names, icons, and orange card text.
            b, g, r = cv2.split(img.astype(np.float32))
            y_score = np.clip(np.minimum(r, g) - b, 0, 255)
            # Suppress low-level background noise (< 35) while keeping anti-aliased yellow edges
            y_score[y_score < 35] = 0
            if np.max(y_score) <= 0:
                return np.zeros_like(img)
            p_hi = max(50.0, float(np.percentile(y_score, 99.5)))
            y_norm = np.clip(y_score * 255.0 / p_hi, 0, 255).astype(np.uint8)
            return cv2.cvtColor(y_norm, cv2.COLOR_GRAY2BGR)

        if not use_binarization:
            if for_ocr:
                # Max(R, G, B) keeps yellow/orange/purple/white text bright while suppressing dark backgrounds
                max_ch = np.max(img, axis=2)
                p_low, p_high = np.percentile(max_ch, (20, 99))
                if p_high > p_low:
                    stretched = np.clip(
                        (max_ch.astype(np.float32) - p_low) * 255.0 / (p_high - p_low),
                        0,
                        255,
                    ).astype(np.uint8)
                    return cv2.cvtColor(stretched, cv2.COLOR_GRAY2BGR)
            return img

        # 2. Convert to Grayscale & Binary Thresholding (optional)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, threshold_val, 255, cv2.THRESH_BINARY)
        return cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR)

    def recognize_text(self, img, threshold_val=150, scale=1, use_binarization=False, use_yellow_filter=True, engine_type="winocr"):
        """
        Preprocesses the image and performs OCR using Windows Media OCR (winocr) or PaddleOCR.
        Returns:
            dict containing:
                'text': Full recognized text as a single string.
                'lines': List of recognized lines (text only).
        """
        proc_img = self.preprocess_image(
            img, 
            threshold_val=threshold_val, 
            scale=scale, 
            use_binarization=use_binarization,
            use_yellow_filter=use_yellow_filter,
            for_ocr=True
        )
        if proc_img is None:
            return {"text": "", "lines": []}

        # Check if there is enough active text content (non-black pixels) to run OCR
        gray_proc = cv2.cvtColor(proc_img, cv2.COLOR_BGR2GRAY)
        non_zero_count = cv2.countNonZero(gray_proc)
        del gray_proc

        if non_zero_count < 80:
            del proc_img
            return {"text": "", "lines": []}

        # 1. Primary: Windows Media OCR (Fastest & Most Accurate on Windows)
        if engine_type in ("winocr", "auto") and sys.platform == "win32":
            try:
                import winocr
                win_lang = self.lang if self.lang else "zh-Hant"
                res = winocr.recognize_cv2_sync(proc_img, lang=win_lang)
                
                text_lines = []
                for line_obj in res.get("lines", []):
                    line_str = line_obj.get("text", "").strip()
                    if not line_str:
                        continue
                    # Remove spaces between Chinese/CJK characters inserted by WinOCR
                    line_clean = re.sub(r'(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])', '', line_str)
                    # Normalize full-width brackets
                    line_clean = re.sub(r'[\u3010\u3014\uff3b]', '[', line_clean)
                    line_clean = re.sub(r'[\u3011\u3015\uff3d亅]', ']', line_clean)
                    
                    if zhconv:
                        try:
                            line_clean = zhconv.convert(line_clean, 'zh-hant')
                        except Exception:
                            pass
                    text_lines.append(line_clean)
                
                if text_lines:
                    full_text = " ".join(text_lines)
                    return {"text": full_text, "lines": text_lines}
            except Exception as e:
                logger.warning(f"WinOCR recognition failed or unavailable: {e}. Falling back to PaddleOCR...")

        # 2. Secondary / Fallback: PaddleOCR
        try:
            paddle_lang_map = {
                "zh-Hant": "chinese_cht",
                "zh-Hans": "ch",
                "en-US": "en",
                "ko-KR": "korean"
            }
            target_lang = paddle_lang_map.get(self.lang, "chinese_cht")

            # Lazy initialize or reload PaddleOCR if language changed
            if self.paddle_ocr is None or getattr(self, "current_paddle_lang", None) != target_lang:
                logger.info(f"Initializing PaddleOCR with model lang: {target_lang}...")
                from paddleocr import PaddleOCR
                self.paddle_ocr = PaddleOCR(
                    use_angle_cls=False, 
                    lang=target_lang,
                    show_log=False,
                    enable_mkldnn=False
                )
                self.current_paddle_lang = target_lang

            # Run PaddleOCR
            result = self.paddle_ocr.ocr(proc_img, cls=False)
            del proc_img
            
            text_lines = []
            if result and result[0]:
                for line_data in result[0]:
                    line_text = line_data[1][0].strip()
                    if not line_text:
                        continue
                    
                    if zhconv:
                        try:
                            line_text = zhconv.convert(line_text, 'zh-hant')
                        except Exception as e:
                            logger.error(f"zhconv convert failed: {e}")
                    
                    text_lines.append(line_text)
            
            full_text = " ".join(text_lines)
            return {
                "text": full_text,
                "lines": text_lines
            }
        except Exception as e:
            logger.error(f"PaddleOCR recognition failed: {e}")
            return {"text": "", "lines": []}
