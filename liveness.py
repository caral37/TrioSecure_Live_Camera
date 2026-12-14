import cv2
import numpy as np

def detect_moire_pattern(image):
    """
    Detects if an image contains Moiré patterns (indicative of a screen).
    """
    if image is None: return 0.0
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    dft = cv2.dft(np.float32(gray), flags=cv2.DFT_COMPLEX_OUTPUT)
    dft_shift = np.fft.fftshift(dft)
    magnitude_spectrum = 20 * np.log(cv2.magnitude(dft_shift[:, :, 0], dft_shift[:, :, 1]) + 1)
    
    h, w = magnitude_spectrum.shape
    center_h, center_w = h // 2, w // 2
    mask_radius = 20
    y, x = np.ogrid[:h, :w]
    mask = (x - center_w)**2 + (y - center_h)**2 <= mask_radius**2
    magnitude_spectrum[mask] = 0
    
    peak_score = np.max(magnitude_spectrum)
    avg_score = np.mean(magnitude_spectrum)
    ratio = peak_score / (avg_score + 1e-6)
    
    return 1.0 - np.clip((ratio - 2.5) / 10.0, 0.0, 1.0)

def detect_blur_liveness(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    variance = cv2.Laplacian(gray, cv2.CV_64F).var()
    return float(np.clip(variance / 150.0, 0.0, 1.0))

def detect_bezel(image, face_box=None):
    """
    Detects rectangular frames or parallel lines indicating a phone.
    Focuses on the area surrounding the face.
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    ih, iw = gray.shape
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    
    lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=80, minLineLength=100, maxLineGap=20)
    if lines is None: return 1.0
        
    v_lines = []
    h_lines = []
    
    if face_box is not None:
        fx, fy, fw, fh = face_box
        buffer = 0 # No background buffer
    else:
        fx, fy, fw, fh = 0, 0, iw, ih
        buffer = 0
        
    for line in lines:
        x1, y1, x2, y2 = line[0]
        if face_box is not None:
            # Look for lines just outside the face
            if not ((fx - buffer < x1 < fx + fw + buffer) and (fy - buffer < y1 < fy + fh + buffer)):
                continue
            # Ignore lines deep inside the face box
            if (fx + 20 < x1 < fx + fw - 20) and (fy + 20 < y1 < fy + fh - 20):
                continue
        
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        if dx < 10: v_lines.append(line)
        if dy < 10: h_lines.append(line)
            
    score = 1.0 - np.clip((len(v_lines) + len(h_lines)) / 8.0, 0.0, 1.0)
    return float(score)

def detect_glare(image, face_box=None):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY)
    
    if face_box is not None:
        fx, fy, fw, fh = face_box
        roi = thresh[max(0, fy):min(gray.shape[0], fy+fh), max(0, fx):min(gray.shape[1], fx+fw)]
    else: roi = thresh

    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(roi)
    if num_labels > 1:
        if np.max(stats[1:, cv2.CC_STAT_AREA]) > 200: return 0.3
    return 1.0

def detect_skin_outside_face(image, face_box=None):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    lower_skin = np.array([0, 30, 60], dtype=np.uint8)
    upper_skin = np.array([20, 255, 255], dtype=np.uint8)
    mask = cv2.inRange(hsv, lower_skin, upper_skin)
    
    if face_box is not None:
        fx, fy, fw, fh = face_box
        mask[max(0,fy):min(mask.shape[0],fy+fh), max(0,fx):min(mask.shape[1],fx+fw)] = 0
        
    skin_pct = np.sum(mask > 0) / (mask.shape[0] * mask.shape[1])
    return 1.0 - np.clip(skin_pct / 0.25, 0.0, 1.0)

def detect_hsv_anomaly(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    s = hsv[:, :, 1]
    return 1.0 - np.clip((np.std(s) - 30.0) / 80.0, 0.0, 1.0)

def detect_edge_continuity(image, face_box=None):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 80, 180)
    lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=120, minLineLength=120, maxLineGap=15)
    if lines is None: return 1.0
    
    frame_lines = 0
    if face_box is not None:
        fx, fy, fw, fh = face_box
        for line in lines:
            x1, y1, x2, y2 = line[0]
            # Only check edges very close to face boundary (within 5px)
            if abs(x1 - fx) < 5 or abs(x1 - (fx+fw)) < 5: frame_lines += 1
            elif abs(y1 - fy) < 5 or abs(y1 - (fy+fh)) < 5: frame_lines += 1
            
    return 1.0 - np.clip(frame_lines / 5.0, 0.0, 1.0)

def is_live(image, face_box=None):
    """
    Final integrated liveness engine.
    """
    if image is None: return False, 0.0, "No image"
    
    metrics = {
        'moire': detect_moire_pattern(image),
        'blur': detect_blur_liveness(image),
        'bezel': detect_bezel(image, face_box),
        'glare': detect_glare(image, face_box),
        # 'skin': detect_skin_outside_face(image, face_box), # Removed to stop checking background area
        'hsv': detect_hsv_anomaly(image),
        'edge': detect_edge_continuity(image, face_box)
    }
    
    # Optimized weights (redistributed 0.15 from 'skin' to other core metrics)
    weights = {
        'moire': 0.18, 
        'blur': 0.12, 
        'bezel': 0.28, 
        'glare': 0.23, 
        'hsv': 0.07, 
        'edge': 0.12
    }
    combined_score = sum(metrics[k] * weights[k] for k in weights)
    
    threshold = 0.58 # Balanced for privacy/security
    live = combined_score > threshold
    
    reason = "Biometric signal organic."
    if not live:
        if metrics['bezel'] < 0.6 or metrics['edge'] < 0.6: reason = "External device geometry detected."
        elif metrics['glare'] < 0.6: reason = "Specular reflection anomaly (Digital Screen)."
        elif metrics['moire'] < 0.5: reason = "Digital grid detected."
        else: reason = "Liveness signature insufficient."
            
    return live, combined_score, reason
