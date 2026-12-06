import cv2
import argparse # parsing arguments from command line


# =========================
# 1. Load image
# =========================
def load_image(path: str):
    img = cv2.imread(path)
    if img is None:
        raise ValueError(f"Cannot read image: {path}")
    return img


# =========================
# 2. resize function
# =========================
def resize_image(img, width: int, height: int):
    return cv2.resize(img, (width, height))


# =========================
# 3. Save image
# =========================
def save_image(path: str, img):
    cv2.imwrite(path, img)


# =========================
# 4. Processing workflow
# =========================
def process_image(input_path, resize_args):
    img = load_image(input_path)

    if resize_args:
        w, h = resize_args
        img = resize_image(img, w, h)

    save_image("output.jpg", img)
    print("Saved to output.jpg")


# =========================
# 5. main
# =========================
def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("-f", "--file", required=True, help="input jpeg file")
    parser.add_argument("-c", "--resize", nargs=2, type=int,
                        metavar=("W", "H"), help="resize width height")

    args = parser.parse_args()

    process_image(args.file, args.resize)


if __name__ == "__main__":
    main()
