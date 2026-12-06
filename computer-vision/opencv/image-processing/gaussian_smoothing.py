import cv2
import argparse


# =========================
# Load image
# =========================
def load_image(path: str):
    img = cv2.imread(path)
    if img is None:
        raise ValueError(f"Cannot read image: {path}")
    return img


# =========================
# Gaussian noise reduction
# =========================
def gaussian_denoise(img, ksize=5, sigma=1.5):
    # Kernel size must be odd (3, 5, 7, ...)
    if ksize % 2 == 0:
        ksize += 1

    return cv2.GaussianBlur(img, (ksize, ksize), sigma)


# =========================
# Save image
# =========================
def save_image(path: str, img):
    cv2.imwrite(path, img)


# =========================
# main flow
# =========================
def process_image(file_path, ksize, sigma):
    img = load_image(file_path)

    img = gaussian_denoise(img, ksize, sigma)

    save_image("output.jpg", img)
    print("Saved to output.jpg")


# =========================
# CLI
# =========================
def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("-f", "--file", required=True, help="input image")
    parser.add_argument("--ksize", type=int, default=5, help="kernel size (odd number)")
    parser.add_argument("--sigma", type=float, default=1.5, help="Gaussian sigma")

    args = parser.parse_args()

    process_image(args.file, args.ksize, args.sigma)


if __name__ == "__main__":
    main()
