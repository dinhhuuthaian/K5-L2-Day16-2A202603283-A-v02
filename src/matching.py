def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    aa = max(0, a[2] - a[0]) * max(0, a[3] - a[1])
    bb = max(0, b[2] - b[0]) * max(0, b[3] - b[1])
    denom = aa + bb - inter
    return inter / denom if denom else 0.0


def evaluate(gts, predictions, height=32, confidence=0.30, overlap=0.50):
    """Match detections to non-crowd people once, in descending score order."""
    available = set(range(len(gts)))
    for detection in sorted(predictions, key=lambda d: -d['confidence']):
        if detection['confidence'] < confidence or not available:
            break
        score, neg_index = max((iou(detection['bbox'], gts[i]), -i) for i in available)
        if score >= overlap:
            available.remove(-neg_index)
    small = [g for g in gts if g[3] - g[1] < height]
    missed = [g for i, g in enumerate(gts) if i in available and g[3] - g[1] < height]
    return small, missed
