# QR Code and Barcode Detection

An image-based computer vision coursework project using OpenCV for preprocessing and ZBar (via pyzbar) for decoding QR codes and supported 1D barcodes. No model training is involved.

## Setup

The application requires two separate decoding dependencies:

| Dependency | Purpose | Installation |
|---|---|---|
| `pyzbar` | Python wrapper for ZBar | `python -m pip install pyzbar` |
| ZBar | Native decoding library | `brew install zbar` on macOS |

Activate your existing Python virtual environment before installing Python packages.

```bash
# macOS: check whether the native library is already installed
brew list --versions zbar
# Only if missing:
brew install zbar
# Install Python dependencies in the active environment
python -m pip install -r requirements.txt
```

On Debian/Ubuntu install `libzbar0` using apt. Windows pyzbar wheels generally include ZBar DLLs; Windows has not been tested here.

### Troubleshooting: pyzbar/ZBar is unavailable (macOS)

The application may report the following even when Homebrew already lists ZBar:

```text
pyzbar/ZBar is unavailable. Install: pip install opencv-python numpy pyzbar; on macOS also run: brew install zbar
```

Homebrew installs the native library, not the Python wrapper. The error can also indicate that the wrapper cannot locate or load the native library. Do not reinstall ZBar immediately.

**1. Check the active Python environment and wrapper.**

```bash
which python
python -m pip --version
python -m pip show pyzbar
brew list --versions zbar
```

If pyzbar is missing, run `python -m pip install pyzbar` or install the requirements again.

**2. Test the import directly to reveal the underlying error.**

```bash
python -c "from pyzbar.pyzbar import decode; print('ZBar is working!')"
```

If this succeeds, proceed to the demonstration tests. If it reports a missing native library despite ZBar being installed, continue below.

**3. Check the Homebrew library location and temporarily expose it to Python.**

```bash
brew --prefix zbar
ls -l "$(brew --prefix zbar)/lib/"
export DYLD_LIBRARY_PATH="$(brew --prefix zbar)/lib${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
python -c "from pyzbar.pyzbar import decode; print('ZBar is working!')"
```

This export applies only to the current terminal session. It may need to be repeated in a new terminal. It is not necessary to change shell startup files permanently. macOS may restrict dynamic library environment variables for some executables.

**4. If the import still fails, check architecture compatibility.**

```bash
python -c "import platform; print(platform.machine())"
file -L "$(brew --prefix zbar)/lib/libzbar.dylib"
```

On Apple Silicon, a native arm64 Python needs a compatible arm64 or universal ZBar library. Use the direct import traceback to diagnose any remaining errors rather than repeatedly reinstalling packages.

**Local validation:** All four demonstration tests were completed successfully on an Apple Silicon Mac. Homebrew listed ZBar 0.23.95 during troubleshooting. The exact underlying import failure and which troubleshooting step resolved it were not recorded.

## Usage

Run from the application directory. Create the output directory if necessary:

```bash
mkdir -p screenshots
```

```bash
python qr_barcode_detection.py -i assets/sample_qrcode.png -o screenshots/qrcode_result.png
python qr_barcode_detection.py -i assets/sample_barcode.png -o screenshots/barcode_result.png
```

For rotated inputs:

```bash
python qr_barcode_detection.py -i assets/rotated_qrcode.png -o screenshots/rotated_qrcode_result.png
python qr_barcode_detection.py -i assets/rotated_barcode.png -o screenshots/rotated_barcode_result.png
```

Add `--no-display` to skip GUI windows. The output path is optional.

## Demonstration results

All input images are synthetic examples generated for this project. No third-party photographs are used.

### 1. QR code detection

| Original input | Annotated decoding result |
|---|---|
| ![Synthetic QR code](assets/sample_qrcode.png) | ![Decoded QR code with red bounding box](screenshots/qrcode_result.png) |

**Result:** Successfully decoded the QR code.

```text
Scanning original image...
Decoded 1 code(s):
  1. Type: QRCODE | Content: AI Coursework 2026 | Preprocessing: original
```

### 2. One-dimensional barcode detection

| Original input | Annotated decoding result |
|---|---|
| ![Synthetic EAN-13 barcode](assets/sample_barcode.png) | ![Decoded barcode with green bounding box](screenshots/barcode_result.png) |

**Result:** Successfully decoded the EAN-13 barcode.

```text
Scanning original image...
Decoded 1 code(s):
  1. Type: EAN13 | Content: 0123456789012 | Preprocessing: original
```

### 3. Rotated QR code (30° counterclockwise)

| Rotated input | Annotated decoding result |
|---|---|
| ![Rotated QR code](assets/rotated_qrcode.png) | ![Decoded rotated QR code](screenshots/rotated_qrcode_result.png) |

```text
Scanning original image...
Decoded 1 code(s):
  1. Type: QRCODE | Content: AI Coursework 2026 | Preprocessing: original
```

### 4. Rotated barcode (35° counterclockwise)

| Rotated input | Annotated decoding result |
|---|---|
| ![Rotated EAN-13 barcode](assets/rotated_barcode.png) | ![Decoded rotated barcode](screenshots/rotated_barcode_result.png) |

```text
Scanning original image...
Decoded 1 code(s):
  1. Type: EAN13 | Content: 0123456789012 | Preprocessing: original
```

Both rotated inputs were generated using an affine rotation with an expanded white canvas to avoid clipping. Both decoded directly using ZBar, without triggering deskewing or rotation fallback. The tests validate these specific orientations, not the fallback itself. The rotated rectangle is an annotation, not evidence that the image was deskewed.

| Example | Decoded type | Expected payload | Result |
|---|---|---|---|
| QR code | QRCODE | `AI Coursework 2026` | Passed |
| Retail barcode | EAN13 | `0123456789012` | Passed |
| Rotated QR (30°) | QRCODE | `AI Coursework 2026` | Passed directly |
| Rotated barcode (35°) | EAN13 | `0123456789012` | Passed directly |

These four examples are functional checks, not an accuracy benchmark.

## Algorithm workflow

```mermaid
flowchart TD
 A[Input image] --> B[Original and preprocessing variants]
 B --> C[ZBar decoding]
 C --> D{Any decoded symbols?}
 D -->|Yes| E[Deduplicate by type and payload]
 D -->|No| F[Estimate angle and deskew]
 F --> G[Retry preprocessing and decoding]
 G --> H{Any decoded symbols?}
 H -->|Yes| E
 H -->|No| I[Try 90 degree rotations]
 I --> J{Success?}
 J -->|Yes| E
 J -->|No| K[Report no readable code]
 E --> L[Fit rotated rectangles and annotate]
 L --> M[Display or export]
```

## Learning notes

- Grayscale removes color information while retaining intensity patterns.
- CLAHE enhances local contrast while limiting amplification; useful for uneven lighting.
- Adaptive thresholding uses local neighborhoods to produce a binary image.
- Deskewing estimates orientation from image gradients, morphological closing, erosion, dilation and the largest contour. White padding during rotation avoids introducing dark borders around codes.
- Quiet zones are blank margins around symbols that help decoders distinguish the code from its surroundings.
- ZBar decodes supported symbologies; OpenCV handles preprocessing and annotation. The original QR-only exercise used `cv2.QRCodeDetector.detectAndDecode()` instead.
- `minAreaRect` fits a minimum-area rotated rectangle around the decoder polygon; `boxPoints` returns its four corners. This is a visualization approximation, not a precise perspective outline.

## Limitations

Deskewing is heuristic and may fail on cluttered images. Rotation fallback only runs when no symbols decode; identical payloads of the same type are deduplicated even if physically separate. Annotations after rotation use the rotated image coordinate system. Poor focus, damage and low resolution can prevent decoding. The examples demonstrate functionality, not measured accuracy or robustness.

## Implementation evolution

The original `qr_deskew.py` exercise used OpenCV's native QR decoder and applied deskewing before decoding. The later `qr_barcode.py` implementation added ZBar support for QR and 1D barcodes, original-image-first decoding, rotation fallbacks and optional output export. The final version retains the improved four-corner rotated rectangle annotation. Only the consolidated script is needed to run this application.
