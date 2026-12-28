import cv2
import numpy as np
from PIL import Image
from typing import Tuple


def apply_gaussian_blur(image: np.ndarray, blur_strength: int = 5) -> np.ndarray:
    kernel_size = max(1, blur_strength * 2 + 1)
    return cv2.GaussianBlur(image, (kernel_size, kernel_size), 0)


def apply_mosaic(image: np.ndarray, mosaic_size: int = 15) -> np.ndarray:
    h, w = image.shape[:2]
    mosaic_size = max(1, mosaic_size)
    temp = cv2.resize(image, (w // mosaic_size, h // mosaic_size), interpolation=cv2.INTER_NEAREST)
    return cv2.resize(temp, (w, h), interpolation=cv2.INTER_NEAREST)


def pil_to_cv2(pil_image: Image.Image) -> np.ndarray:
    if pil_image.mode == 'RGB':
        return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
    elif pil_image.mode == 'RGBA':
        return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGBA2BGRA)
    else:
        return np.array(pil_image)


def cv2_to_pil(cv2_image: np.ndarray) -> Image.Image:
    if len(cv2_image.shape) == 3:
        if cv2_image.shape[2] == 3:
            return Image.fromarray(cv2.cvtColor(cv2_image, cv2.COLOR_BGR2RGB))
        elif cv2_image.shape[2] == 4:
            return Image.fromarray(cv2.cvtColor(cv2_image, cv2.COLOR_BGRA2RGBA))
    return Image.fromarray(cv2_image)
