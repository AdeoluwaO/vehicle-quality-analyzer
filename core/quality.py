import cv2 as cv
import numpy as np


def compute_blur_score(image: np.ndarray):
    if len(image.shape) == 3:
        gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
    else:
        gray = image
    variance = cv.Laplacian(gray, cv.CV_64F).var()
    return variance