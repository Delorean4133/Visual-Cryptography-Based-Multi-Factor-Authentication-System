"""
vc_core.py — Visual Cryptography Core Engine
2-out-of-2 Visual Cryptography scheme for Multi-Factor Authentication.

Supports:
  - CLI usage (python vc_core.py -i image.png -o output/)
  - Streamlit UI (import VisualCryptographyCore and use adapter methods)
"""

import cv2
import numpy as np
import os
import argparse
import sys
from pathlib import Path
from datetime import datetime
import io


class VisualCryptographyCore:
    """
    Implements a 2-out-of-2 Visual Cryptography scheme for multi-factor authentication.
    Works both as a standalone CLI tool and as a UI-importable module.
    """

    def __init__(self, input_path=None, output_dir="output",
                 server_share_name=None, user_share_name=None,
                 reconstructed_name=None, result_file_name=None):
        """
        Initialize the Visual Cryptography authentication system.

        Args:
            input_path:          Path to input image (required for CLI mode, optional for UI mode)
            output_dir:          Directory to save output files
            server_share_name:   Custom name for server share (default: server_share.png)
            user_share_name:     Custom name for user share (default: user_share.png)
            reconstructed_name:  Custom name for reconstructed image (default: reconstructed.png)
            result_file_name:    Custom name for result text file (default: result.txt)
        """
        # Input path is optional (UI mode passes bytes directly)
        if input_path is not None:
            self.input_path = self._validate_input_path(input_path)
        else:
            self.input_path = None

        # Validate and create output directory
        self.output_dir = self._validate_output_dir(output_dir)

        # Output filenames with defaults
        self.server_share_name  = server_share_name  or "server_share.png"
        self.user_share_name    = user_share_name    or "user_share.png"
        self.reconstructed_name = reconstructed_name or "reconstructed.png"
        self.result_file_name   = result_file_name   or "result.txt"

        # Image data
        self.original_image = None
        self.binary_image   = None
        self.share1         = None   # Server share
        self.share2         = None   # User share
        self.reconstructed  = None

        # UI-facing log buffer (populated alongside print statements)
        self.logs = []

        if input_path is not None:
            self._log_print("[INFO] Visual Cryptography Authentication System initialized")
            self._log_print(f"[INFO] Input path: {self.input_path}")
            self._log_print(f"[INFO] Output directory: {self.output_dir}")

    # ─────────────────────────────────────────────────────────────
    #  INTERNAL HELPERS
    # ─────────────────────────────────────────────────────────────

    def _log_print(self, msg: str):
        """Print to terminal AND store in self.logs for UI display."""
        print(msg)
        self.logs.append(msg)

    def _validate_input_path(self, input_path: str) -> str:
        """
        Validate input image path and return normalized absolute path.

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError:        If file extension is unsupported or size is invalid
        """
        if not input_path:
            raise ValueError("Input path cannot be empty")

        path = Path(input_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Input image not found: {input_path}\n"
                f"Please provide a valid image file path."
            )

        if not path.is_file():
            raise ValueError(f"Path is not a file: {input_path}")

        supported_formats = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tif', '.webp'}
        if path.suffix.lower() not in supported_formats:
            raise ValueError(
                f"Unsupported image format: {path.suffix}\n"
                f"Supported formats: {', '.join(supported_formats)}"
            )

        file_size_mb = path.stat().st_size / (1024 * 1024)
        if file_size_mb > 100:
            raise ValueError(
                f"Image file too large: {file_size_mb:.2f} MB\n"
                f"Maximum allowed size: 100 MB"
            )

        return str(path.resolve())

    def _validate_output_dir(self, output_dir: str) -> str:
        """
        Validate and create output directory, returning its absolute path.

        Raises:
            PermissionError: If directory can't be created or isn't writable
            OSError:         On other filesystem errors
        """
        if not output_dir:
            raise ValueError("Output directory cannot be empty")

        path = Path(output_dir)

        try:
            path.mkdir(parents=True, exist_ok=True)
        except PermissionError:
            raise PermissionError(
                f"Permission denied: Cannot create output directory at {output_dir}"
            )
        except OSError as e:
            raise OSError(f"Failed to create output directory: {e}")

        if not os.access(path, os.W_OK):
            raise PermissionError(
                f"Output directory is not writable: {output_dir}"
            )

        return str(path.resolve())

    def _array_to_grayscale(self, image: np.ndarray) -> np.ndarray:
        """Convert any OpenCV-loaded image to grayscale, handling all channel formats."""
        if len(image.shape) == 3:
            if image.shape[2] == 4:
                self._log_print("[INFO] Converted BGRA image to grayscale (alpha channel removed)")
                return cv2.cvtColor(image, cv2.COLOR_BGRA2GRAY)
            else:
                self._log_print("[INFO] Converted color image to grayscale")
                return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        elif len(image.shape) == 2:
            self._log_print("[INFO] Image is already grayscale")
            return image.copy()
        else:
            raise ValueError(f"Unsupported image format with {len(image.shape)} dimensions")

    def _validate_image_dimensions(self, h: int, w: int):
        """Validate image is within acceptable pixel dimensions."""
        if h < 10 or w < 10:
            raise ValueError(
                f"Image too small: {w}x{h} pixels. Minimum size: 10x10 pixels."
            )
        if h > 10000 or w > 10000:
            raise ValueError(
                f"Image too large: {w}x{h} pixels. Maximum size: 10000x10000 pixels."
            )

    # ─────────────────────────────────────────────────────────────
    #  STEP 1 — LOAD IMAGE
    # ─────────────────────────────────────────────────────────────

    def load_image(self) -> np.ndarray:
        """
        Load the input image from disk (CLI mode).
        Converts to grayscale if the image is in color.

        Returns:
            Loaded grayscale image as numpy array

        Raises:
            ValueError: If image cannot be read or dimensions are invalid
        """
        self._log_print("\n[STEP 1] Loading input image...")

        image = cv2.imread(self.input_path, cv2.IMREAD_UNCHANGED)
        if image is None:
            raise ValueError(
                f"Failed to read image from: {self.input_path}\n"
                f"Please ensure the file is a valid image format."
            )

        self.original_image = self._array_to_grayscale(image)

        h, w = self.original_image.shape
        self._validate_image_dimensions(h, w)

        self._log_print(f"[SUCCESS] Image loaded: {w}x{h} pixels")
        return self.original_image

    def load_from_bytes(self, file_bytes: bytes) -> np.ndarray:
        """
        UI adapter — load image from raw bytes (e.g. Streamlit uploaded file).
        Performs the same grayscale conversion and validation as load_image().

        Args:
            file_bytes: Raw image bytes

        Returns:
            Loaded grayscale image as numpy array
        """
        self._log_print("\n[STEP 1] Loading image from upload...")

        nparr = np.frombuffer(file_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_UNCHANGED)
        if image is None:
            raise ValueError(
                "Could not decode uploaded image.\n"
                "Please upload a valid PNG / JPG / BMP / WEBP / TIFF file."
            )

        self.original_image = self._array_to_grayscale(image)

        h, w = self.original_image.shape
        self._validate_image_dimensions(h, w)

        self._log_print(f"[SUCCESS] Image loaded from upload: {w}x{h} pixels")
        return self.original_image

    def load_from_array(self, array: np.ndarray) -> np.ndarray:
        """
        UI adapter — load image directly from a numpy array (e.g. already decoded).

        Args:
            array: Image as numpy array (RGB or grayscale)

        Returns:
            Grayscale numpy array
        """
        self._log_print("\n[STEP 1] Loading image from array...")
        if len(array.shape) == 3:
            self.original_image = cv2.cvtColor(array, cv2.COLOR_RGB2GRAY)
            self._log_print("[INFO] Converted RGB array to grayscale")
        else:
            self.original_image = array.copy()
            self._log_print("[INFO] Array is already grayscale")

        h, w = self.original_image.shape
        self._validate_image_dimensions(h, w)

        self._log_print(f"[SUCCESS] Image loaded from array: {w}x{h} pixels")
        return self.original_image

    # ─────────────────────────────────────────────────────────────
    #  STEP 2 — BINARIZE
    # ─────────────────────────────────────────────────────────────

    def convert_to_binary(self) -> np.ndarray:
        """
        Convert grayscale image to binary using Otsu's automatic thresholding.

        Returns:
            Binary image (0 = black, 255 = white) as numpy array
        """
        self._log_print("\n[STEP 2] Converting image to binary (black & white)...")

        if self.original_image is None:
            raise ValueError("Original image not loaded. Call load_image() or load_from_bytes() first.")

        _, self.binary_image = cv2.threshold(
            self.original_image,
            0, 255,
            cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )

        black_pixels = np.sum(self.binary_image == 0)
        white_pixels = np.sum(self.binary_image == 255)
        total = black_pixels + white_pixels

        self._log_print(f"[INFO] Binary conversion complete")
        self._log_print(f"[INFO] Black pixels: {black_pixels} ({black_pixels/total*100:.2f}%)")
        self._log_print(f"[INFO] White pixels: {white_pixels} ({white_pixels/total*100:.2f}%)")

        return self.binary_image

    # ─────────────────────────────────────────────────────────────
    #  STEP 3 — GENERATE SHARES
    # ─────────────────────────────────────────────────────────────

    def generate_shares(self, seed: int = 42):
        """
        Generate two visual cryptography shares using 2x2 pixel expansion.

        Black pixel  -> both shares get identical random 2x2 pattern
                        (overlay produces dark/covered result)
        White pixel  -> shares get complementary 2x2 patterns
                        (overlay produces fully covered / white result)

        Args:
            seed: Random seed for reproducibility (change to get different-looking shares)

        Returns:
            Tuple (share1, share2) as numpy arrays
        """
        self._log_print("\n[STEP 3] Generating Visual Cryptography shares (2-out-of-2 scheme)...")

        if self.binary_image is None:
            raise ValueError("Binary image not created. Call convert_to_binary() first.")

        h, w = self.binary_image.shape
        share_h, share_w = h * 2, w * 2

        self.share1 = np.zeros((share_h, share_w), dtype=np.uint8)
        self.share2 = np.zeros((share_h, share_w), dtype=np.uint8)

        np.random.seed(seed)

        self._log_print("[INFO] Processing each pixel and generating share patterns...")

        for i in range(h):
            for j in range(w):
                pixel_value = self.binary_image[i, j]
                bi, bj = i * 2, j * 2

                if pixel_value == 255:   # White pixel -> complementary patterns
                    pattern1 = np.random.randint(0, 2, (2, 2), dtype=np.uint8) * 255
                    pattern2 = 255 - pattern1
                else:                    # Black pixel -> identical patterns
                    pattern1 = np.random.randint(0, 2, (2, 2), dtype=np.uint8) * 255
                    pattern2 = pattern1.copy()

                self.share1[bi:bi+2, bj:bj+2] = pattern1
                self.share2[bi:bi+2, bj:bj+2] = pattern2

        self._log_print(f"[SUCCESS] Shares generated")
        self._log_print(f"[INFO] Share dimensions: {share_h}x{share_w} pixels (expanded from {h}x{w})")
        self._log_print(f"[INFO] Share 1 (Server): Random noise pattern")
        self._log_print(f"[INFO] Share 2 (User):   Random noise pattern")
        self._log_print(f"[INFO] Individually, shares reveal NO information about the original image")

        return self.share1, self.share2

    # ─────────────────────────────────────────────────────────────
    #  STEP 4 — RECONSTRUCT
    # ─────────────────────────────────────────────────────────────

    def reconstruct_image(self) -> np.ndarray:
        """
        Reconstruct original image by overlaying both shares using bitwise OR.
        Downsamples 2x2 blocks back to single pixels by averaging.

        Returns:
            Reconstructed binary image as numpy array
        """
        self._log_print("\n[STEP 4] Reconstructing original image from shares...")

        if self.share1 is None or self.share2 is None:
            raise ValueError("Shares not generated. Call generate_shares() first.")

        overlaid = cv2.bitwise_or(self.share1, self.share2)

        h, w = self.binary_image.shape
        reconstructed_resized = np.zeros((h, w), dtype=np.uint8)

        for i in range(h):
            for j in range(w):
                block = overlaid[i*2:i*2+2, j*2:j*2+2]
                avg_value = np.mean(block)
                reconstructed_resized[i, j] = 255 if avg_value > 192 else 0

        self.reconstructed = reconstructed_resized

        self._log_print("[SUCCESS] Image reconstructed from shares")
        self._log_print(f"[INFO] Reconstructed image dimensions: {w}x{h} pixels")

        return self.reconstructed

    # ─────────────────────────────────────────────────────────────
    #  STEP 5 — SIMILARITY
    # ─────────────────────────────────────────────────────────────

    def calculate_similarity(self) -> float:
        """
        Calculate pixel-wise similarity between reconstructed and original binary image.

        Returns:
            Similarity percentage (0-100)
        """
        self._log_print("\n[STEP 5] Calculating similarity between reconstructed and original image...")

        if self.reconstructed is None or self.binary_image is None:
            raise ValueError("Reconstructed or binary image missing.")

        recon = self.reconstructed
        if recon.shape != self.binary_image.shape:
            recon = cv2.resize(
                recon,
                (self.binary_image.shape[1], self.binary_image.shape[0]),
                interpolation=cv2.INTER_NEAREST
            )

        matching_pixels = np.sum(recon == self.binary_image)
        total_pixels    = self.binary_image.size
        similarity      = (matching_pixels / total_pixels) * 100

        self._log_print(f"[INFO] Matching pixels: {matching_pixels} / {total_pixels}")
        self._log_print(f"[INFO] Similarity: {similarity:.2f}%")

        return similarity

    # ─────────────────────────────────────────────────────────────
    #  STEP 6 — AUTHENTICATE
    # ─────────────────────────────────────────────────────────────

    def authenticate(self, threshold: float = 85.0):
        """
        Run similarity check and make authentication decision.

        Args:
            threshold: Minimum similarity % required to grant access

        Returns:
            Tuple (success: bool, similarity: float, message: str)
        """
        self._log_print("\n[STEP 6] Performing authentication verification...")

        similarity = self.calculate_similarity()

        if similarity >= threshold:
            success = True
            message = "AUTHENTICATION SUCCESS"
            self._log_print(f"[SUCCESS] {message}")
            self._log_print(f"[INFO] Similarity ({similarity:.2f}%) >= Threshold ({threshold}%)")
        else:
            success = False
            message = "AUTHENTICATION FAILURE"
            self._log_print(f"[FAILURE] {message}")
            self._log_print(f"[INFO] Similarity ({similarity:.2f}%) < Threshold ({threshold}%)")

        return success, similarity, message

    # ─────────────────────────────────────────────────────────────
    #  STEP 7 — SAVE OUTPUTS
    # ─────────────────────────────────────────────────────────────

    def save_outputs(self, similarity: float, auth_result: bool,
                     auth_message: str, auth_threshold: float = 85.0):
        """
        Save all output files: server share, user share, reconstructed image, result.txt.

        Args:
            similarity:      Similarity percentage score
            auth_result:     Boolean authentication result
            auth_message:    Authentication message string
            auth_threshold:  Threshold used during authentication

        Raises:
            IOError: If any file cannot be saved
        """
        self._log_print("\n[STEP 7] Saving outputs to disk...")

        saved_files = []

        try:
            # Server share
            server_path = os.path.join(self.output_dir, self.server_share_name)
            if not cv2.imwrite(server_path, self.share1):
                raise IOError(f"Failed to save server share to: {server_path}")
            saved_files.append(server_path)
            self._log_print(f"[SAVED] Server share: {server_path}")

            # User share
            user_path = os.path.join(self.output_dir, self.user_share_name)
            if not cv2.imwrite(user_path, self.share2):
                raise IOError(f"Failed to save user share to: {user_path}")
            saved_files.append(user_path)
            self._log_print(f"[SAVED] User share: {user_path}")

            # Reconstructed image
            reconstructed_path = os.path.join(self.output_dir, self.reconstructed_name)
            if not cv2.imwrite(reconstructed_path, self.reconstructed):
                raise IOError(f"Failed to save reconstructed image to: {reconstructed_path}")
            saved_files.append(reconstructed_path)
            self._log_print(f"[SAVED] Reconstructed image: {reconstructed_path}")

            # Result text file
            result_path = os.path.join(self.output_dir, self.result_file_name)
            try:
                with open(result_path, 'w', encoding='utf-8') as f:
                    f.write("Visual Cryptography Authentication Results\n")
                    f.write("=" * 50 + "\n\n")
                    f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                    if self.input_path:
                        f.write(f"Input Image: {self.input_path}\n")
                    f.write(f"Original Image Size: {self.original_image.shape[1]}x{self.original_image.shape[0]} pixels\n")
                    f.write(f"Share Size: {self.share1.shape[1]}x{self.share1.shape[0]} pixels\n\n")
                    f.write(f"Similarity Score: {similarity:.2f}%\n")
                    f.write(f"Authentication Threshold: {auth_threshold:.2f}%\n")
                    f.write(f"Authentication Result: {auth_message}\n")
                    f.write(f"Status: {'SUCCESS' if auth_result else 'FAILURE'}\n\n")
                    f.write("Output Files:\n")
                    f.write(f"  - Server Share:        {self.server_share_name}\n")
                    f.write(f"  - User Share:          {self.user_share_name}\n")
                    f.write(f"  - Reconstructed Image: {self.reconstructed_name}\n")
            except IOError as e:
                raise IOError(f"Failed to save result file to: {result_path}\nError: {e}")

            saved_files.append(result_path)
            self._log_print(f"[SAVED] Result file: {result_path}")
            self._log_print(f"[SUCCESS] All outputs saved successfully!")
            self._log_print(f"[INFO] Total files saved: {len(saved_files)}")

        except Exception as e:
            self._log_print(f"[ERROR] Failed to save outputs: {str(e)}")
            self._log_print(f"[INFO] Successfully saved files before error: {saved_files}")
            raise

    # ─────────────────────────────────────────────────────────────
    #  FULL PIPELINE — CLI
    # ─────────────────────────────────────────────────────────────

    def run(self, auth_threshold: float = 85.0):
        """
        Run the complete CLI pipeline:
        Load -> Binarize -> Generate Shares -> Reconstruct -> Authenticate -> Save

        Args:
            auth_threshold: Similarity % required to pass authentication

        Returns:
            Tuple (success: bool, similarity: float)
        """
        print("\n" + "=" * 60)
        print("VISUAL CRYPTOGRAPHY MULTI-FACTOR AUTHENTICATION SYSTEM")
        print("=" * 60)

        try:
            self.load_image()
            self.convert_to_binary()
            self.generate_shares()
            self.reconstruct_image()
            success, similarity, message = self.authenticate(auth_threshold)
            self.save_outputs(similarity, success, message, auth_threshold)

            print("\n" + "=" * 60)
            print("PROCESS COMPLETED SUCCESSFULLY")
            print("=" * 60)
            print(f"\nFinal Result: {message}")
            print(f"Similarity:   {similarity:.2f}%")
            print(f"\nCheck the '{self.output_dir}' directory for output files:")
            print(f"  - {self.server_share_name}")
            print(f"  - {self.user_share_name}")
            print(f"  - {self.reconstructed_name}")
            print(f"  - {self.result_file_name}")

            return success, similarity

        except FileNotFoundError as e:
            print(f"\n[ERROR] File not found: {str(e)}")
            sys.exit(1)
        except ValueError as e:
            print(f"\n[ERROR] Invalid input: {str(e)}")
            sys.exit(1)
        except PermissionError as e:
            print(f"\n[ERROR] Permission denied: {str(e)}")
            sys.exit(1)
        except IOError as e:
            print(f"\n[ERROR] I/O error: {str(e)}")
            sys.exit(1)
        except Exception as e:
            print(f"\n[ERROR] Unexpected error: {str(e)}")
            print(f"[ERROR] Error type: {type(e).__name__}")
            import traceback
            traceback.print_exc()
            sys.exit(1)

    # ─────────────────────────────────────────────────────────────
    #  FULL PIPELINE — UI ADAPTER
    # ─────────────────────────────────────────────────────────────

    def run_full_pipeline(self, file_bytes: bytes,
                          threshold: float = 85.0, seed: int = 42) -> dict:
        """
        UI adapter — one-call pipeline that accepts raw image bytes.
        Runs all steps and returns a results dict for the Streamlit app.
        Also saves all outputs to disk (same as CLI mode).

        Args:
            file_bytes: Raw bytes from uploaded file
            threshold:  Authentication similarity threshold
            seed:       Random seed for share generation

        Returns:
            Dict with keys: original, binary, share1, share2, reconstructed,
                            similarity, success, message, logs
        """
        self.load_from_bytes(file_bytes)
        self.convert_to_binary()
        self.generate_shares(seed=seed)
        self.reconstruct_image()
        success, similarity, message = self.authenticate(threshold)

        # Save to disk so output/ folder is always populated (same as CLI)
        self.save_outputs(similarity, success, message, threshold)

        return {
            "original":      self.original_image,
            "binary":        self.binary_image,
            "share1":        self.share1,
            "share2":        self.share2,
            "reconstructed": self.reconstructed,
            "similarity":    similarity,
            "success":       success,
            "message":       message,
            "logs":          self.logs,
        }


# ─────────────────────────────────────────────────────────────────
#  CLI — argument parser
# ─────────────────────────────────────────────────────────────────

def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Visual Cryptography Multi-Factor Authentication System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage with default paths
  python vc_core.py

  # Specify custom input and output
  python vc_core.py -i my_image.png -o results/

  # Custom threshold and filenames
  python vc_core.py -i input.png -o output/ -t 90.0 --server-share server.png
        """
    )

    parser.add_argument('-i', '--input',
        type=str, default='input/original.png',
        help='Path to input image file (default: input/original.png)')

    parser.add_argument('-o', '--output',
        type=str, default='output',
        help='Output directory for generated files (default: output)')

    parser.add_argument('-t', '--threshold',
        type=float, default=85.0,
        help='Authentication similarity threshold %% (default: 85.0)')

    parser.add_argument('--server-share',
        type=str, default=None,
        help='Custom filename for server share (default: server_share.png)')

    parser.add_argument('--user-share',
        type=str, default=None,
        help='Custom filename for user share (default: user_share.png)')

    parser.add_argument('--reconstructed',
        type=str, default=None,
        help='Custom filename for reconstructed image (default: reconstructed.png)')

    parser.add_argument('--result-file',
        type=str, default=None,
        help='Custom filename for result text file (default: result.txt)')

    return parser.parse_args()


def main():
    args = parse_arguments()

    try:
        vc = VisualCryptographyCore(
            input_path=args.input,
            output_dir=args.output,
            server_share_name=args.server_share,
            user_share_name=args.user_share,
            reconstructed_name=args.reconstructed,
            result_file_name=args.result_file
        )
        success, similarity = vc.run(auth_threshold=args.threshold)
        sys.exit(0 if success else 1)

    except KeyboardInterrupt:
        print("\n[INFO] Process interrupted by user")
        sys.exit(130)
    except SystemExit:
        raise
    except Exception as e:
        print(f"\n[FATAL ERROR] {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
