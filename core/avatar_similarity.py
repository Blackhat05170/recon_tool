import math
from io import BytesIO
from urllib.parse import urlparse

try:
    from PIL import Image
except ImportError:  # pragma: no cover - handled at runtime
    Image = None

try:
    from .request_utils import rate_limited_get
except ImportError:
    from request_utils import rate_limited_get


SIMILARITY_NOTE = "visual similarity only, not identity confirmation"
REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; BlackRecon/1.0)"
}


def is_public_http_url(url):
    parsed = urlparse(url)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def dct_1d(values):
    size = len(values)
    output = [0.0] * size
    factor = math.pi / (2.0 * size)
    base_scale = math.sqrt(1.0 / size)
    scale = math.sqrt(2.0 / size)

    for frequency in range(size):
        total = 0.0
        for index, value in enumerate(values):
            total += value * math.cos((2 * index + 1) * frequency * factor)
        output[frequency] = (base_scale if frequency == 0 else scale) * total
    return output


def dct_2d(matrix):
    row_transformed = [dct_1d(row) for row in matrix]
    size = len(row_transformed)
    output = [[0.0 for _ in range(size)] for _ in range(size)]

    for column in range(size):
        column_values = [row_transformed[row][column] for row in range(size)]
        transformed_column = dct_1d(column_values)
        for row in range(size):
            output[row][column] = transformed_column[row]

    return output


def compute_phash(image_bytes):
    if Image is None:
        raise RuntimeError("Pillow is not installed")

    with Image.open(BytesIO(image_bytes)) as image:
        grayscale = image.convert("L").resize((32, 32))
        pixels = list(grayscale.getdata())

    matrix = [pixels[index * 32:(index + 1) * 32] for index in range(32)]
    transformed = dct_2d(matrix)
    top_left = [transformed[row][column] for row in range(8) for column in range(8)]
    median_source = sorted(top_left[1:])
    median = median_source[len(median_source) // 2] if median_source else 0.0
    return [1 if value > median else 0 for value in top_left]


def hamming_distance(hash_a, hash_b):
    return sum(1 for bit_a, bit_b in zip(hash_a, hash_b) if bit_a != bit_b)


def compare_public_images(image_a_url, image_b_url):
    result = {
        "image_a": image_a_url,
        "image_b": image_b_url,
        "similarity_score": 0,
        "note": SIMILARITY_NOTE,
    }

    if not is_public_http_url(image_a_url) or not is_public_http_url(image_b_url):
        result["note"] = "comparison unavailable: unsupported image URL format; " + SIMILARITY_NOTE
        return result

    if Image is None:
        result["note"] = "comparison unavailable: Pillow is not installed; " + SIMILARITY_NOTE
        return result

    try:
        response_a = rate_limited_get(
            image_a_url,
            timeout=8,
            headers=REQUEST_HEADERS,
            allow_redirects=True,
        )
        response_b = rate_limited_get(
            image_b_url,
            timeout=8,
            headers=REQUEST_HEADERS,
            allow_redirects=True,
        )
    except Exception as error:  # pragma: no cover - network dependent
        result["note"] = f"comparison unavailable: {error}; {SIMILARITY_NOTE}"
        return result

    if "image" not in response_a.headers.get("Content-Type", "").lower():
        result["note"] = "comparison unavailable: first URL did not return a public image; " + SIMILARITY_NOTE
        return result
    if "image" not in response_b.headers.get("Content-Type", "").lower():
        result["note"] = "comparison unavailable: second URL did not return a public image; " + SIMILARITY_NOTE
        return result

    try:
        hash_a = compute_phash(response_a.content)
        hash_b = compute_phash(response_b.content)
    except Exception as error:  # pragma: no cover - image decoding dependent
        result["note"] = f"comparison unavailable: {error}; {SIMILARITY_NOTE}"
        return result

    distance = hamming_distance(hash_a, hash_b)
    similarity_score = round(((64 - distance) / 64) * 100)
    result["similarity_score"] = max(0, min(100, similarity_score))
    return result


def compare_public_image_set(profile_images):
    unique_images = []
    seen = set()

    for item in profile_images:
        url = item.get("url", "")
        if not url or url in seen:
            continue
        seen.add(url)
        unique_images.append(item)

    comparisons = []
    for left_index in range(len(unique_images)):
        for right_index in range(left_index + 1, len(unique_images)):
            comparison = compare_public_images(
                unique_images[left_index]["url"],
                unique_images[right_index]["url"],
            )
            comparison["platform_a"] = unique_images[left_index].get("platform", "")
            comparison["platform_b"] = unique_images[right_index].get("platform", "")
            comparisons.append(comparison)

    return comparisons
