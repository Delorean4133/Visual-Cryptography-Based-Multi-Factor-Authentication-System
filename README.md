# VC-MFA System — Setup & Run Guide

## Quick Start (3 steps)

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

### 3. Open browser
The app opens automatically at `http://localhost:8501`

---

## Project Structure
```
vc_mfa_ui/
├── app.py           ← Streamlit UI (run this)
├── vc_core.py       ← Visual Cryptography algorithm
├── requirements.txt ← Python dependencies
└── README.md
```

## Features
- **Drag-and-drop** image upload (PNG, JPG, BMP, WEBP, TIFF)
- Works with **any image** — faces, animals, plants, objects, logos
- **Live share visualization** — see both random-noise shares
- **Animated pipeline** progress (Load → Binarize → Shares → Reconstruct → Auth)
- **Authentication simulation** with valid user vs. attacker scenario
- Adjustable **similarity threshold** via sidebar slider
- **Download** all outputs (shares, reconstructed image)
- System **log terminal** showing each step

## For Jury Demo
1. Upload a face/animal/plant image → show shares look like random noise
2. Point out similarity score and threshold
3. Show ACCESS GRANTED banner
4. Switch to "Attacker" tab → upload a different image → show ACCESS DENIED
5. Change the seed in sidebar → same image, different shares → still authenticates

## Algorithm Summary
- **2-out-of-2 Visual Cryptography (Naor-Shamir scheme)**
- Black pixels → identical 2×2 random patterns in both shares
- White pixels → complementary 2×2 patterns in both shares
- Overlay (OR) → reveals secret; no computation needed
- Pixel-wise similarity vs. original binary → authentication decision
