"""
VC-MFA: Visual Cryptography Multi-Factor Authentication
Streamlit Demo App — Jury Presentation Version
"""

import streamlit as st
import numpy as np
import cv2
from PIL import Image
import io
import time
import base64
import os
import json
import hashlib

# ─────────────────────────────────────────────
#  USER DATABASE SETUP
# ─────────────────────────────────────────────

DB_PATH = "users_db.json"
SERVER_SHARE_DIR = "server_shares"
TEMPLATE_DIR = "templates"

os.makedirs(SERVER_SHARE_DIR, exist_ok=True)
os.makedirs(TEMPLATE_DIR, exist_ok=True)

def load_db():
    if not os.path.exists(DB_PATH):
        return {}
    with open(DB_PATH, "r") as f:
        return json.load(f)

def save_db(db):
    with open(DB_PATH, "w") as f:
        json.dump(db, f, indent=4)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

from vc_core import VisualCryptographyCore

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="VC-MFA System",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
#  CUSTOM CSS  — dark cyber aesthetic
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;700;800&display=swap');

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
    background-color: #080d14;
    color: #e2e8f0;
}
.stApp { background: #080d14; }

/* ── Header banner ── */
.vc-header {
    background: linear-gradient(135deg, #0f1f3d 0%, #0a1628 50%, #061020 100%);
    border: 1px solid #1e3a5f;
    border-radius: 16px;
    padding: 36px 40px;
    margin-bottom: 32px;
    position: relative;
    overflow: hidden;
}
.vc-header::before {
    content: '';
    position: absolute;
    top: -40px; right: -40px;
    width: 200px; height: 200px;
    background: radial-gradient(circle, rgba(0,180,255,0.08) 0%, transparent 70%);
    border-radius: 50%;
}
.vc-header h1 {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: 2.2rem;
    color: #ffffff;
    margin: 0 0 6px 0;
    letter-spacing: -0.5px;
}
.vc-header p {
    color: #7ea8d4;
    font-size: 1rem;
    margin: 0;
    font-family: 'Space Mono', monospace;
}
.badge {
    display: inline-block;
    background: rgba(0,180,255,0.12);
    border: 1px solid rgba(0,180,255,0.3);
    color: #00b4ff;
    padding: 3px 12px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-family: 'Space Mono', monospace;
    margin-bottom: 14px;
    letter-spacing: 1px;
}

/* ── Step cards ── */
.step-card {
    background: #0d1a2e;
    border: 1px solid #1a2f4a;
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 12px;
    position: relative;
}
.step-card .step-num {
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    color: #00b4ff;
    letter-spacing: 2px;
    margin-bottom: 4px;
}
.step-card h3 {
    font-weight: 700;
    font-size: 1.05rem;
    color: #e2e8f0;
    margin: 0 0 6px 0;
}
.step-card p {
    font-size: 0.85rem;
    color: #7ea8d4;
    margin: 0;
    line-height: 1.5;
}

/* ── Image containers ── */
.img-frame {
    background: #0d1a2e;
    border: 1px solid #1a2f4a;
    border-radius: 10px;
    padding: 12px;
    text-align: center;
}
.img-label {
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    color: #7ea8d4;
    letter-spacing: 1px;
    margin-bottom: 8px;
    text-transform: uppercase;
}

/* ── Result banner ── */
.result-granted {
    background: linear-gradient(135deg, #0a2e1a, #0d3320);
    border: 1px solid #1a6b3a;
    border-left: 4px solid #22c55e;
    border-radius: 12px;
    padding: 24px 28px;
    margin: 20px 0;
}
.result-denied {
    background: linear-gradient(135deg, #2e0a0a, #331010);
    border: 1px solid #6b1a1a;
    border-left: 4px solid #ef4444;
    border-radius: 12px;
    padding: 24px 28px;
    margin: 20px 0;
}
.result-granted h2, .result-denied h2 {
    font-size: 1.6rem;
    font-weight: 800;
    margin: 0 0 6px 0;
}
.result-granted h2 { color: #22c55e; }
.result-denied h2  { color: #ef4444; }
.result-granted p, .result-denied p {
    font-family: 'Space Mono', monospace;
    font-size: 0.82rem;
    color: #94a3b8;
    margin: 0;
}

/* ── Metric cards ── */
.metric-row {
    display: flex;
    gap: 12px;
    margin: 16px 0;
}
.metric-card {
    flex: 1;
    background: #0d1a2e;
    border: 1px solid #1a2f4a;
    border-radius: 10px;
    padding: 16px 20px;
    text-align: center;
}
.metric-card .val {
    font-family: 'Space Mono', monospace;
    font-size: 1.6rem;
    font-weight: 700;
    color: #00b4ff;
}
.metric-card .lbl {
    font-size: 0.72rem;
    color: #7ea8d4;
    margin-top: 4px;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* ── Log terminal ── */
.log-terminal {
    background: #050a10;
    border: 1px solid #1a2f4a;
    border-radius: 10px;
    padding: 16px 20px;
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    color: #4ade80;
    line-height: 1.8;
    max-height: 200px;
    overflow-y: auto;
}
.log-terminal .log-line::before {
    content: '▸ ';
    color: #00b4ff;
}

/* ── Upload zone ── */
.upload-hint {
    font-family: 'Space Mono', monospace;
    font-size: 0.72rem;
    color: #4a6a8a;
    text-align: center;
    margin-top: 8px;
}

/* ── Progress steps ── */
.pipeline-steps {
    display: flex;
    gap: 0;
    margin: 24px 0;
    align-items: center;
}
.pipe-step {
    flex: 1;
    text-align: center;
    padding: 10px 6px;
    background: #0d1a2e;
    border: 1px solid #1a2f4a;
    font-size: 0.72rem;
    color: #4a6a8a;
    font-family: 'Space Mono', monospace;
}
.pipe-step.active {
    background: rgba(0,180,255,0.1);
    border-color: rgba(0,180,255,0.4);
    color: #00b4ff;
}
.pipe-step.done {
    background: rgba(34,197,94,0.08);
    border-color: rgba(34,197,94,0.3);
    color: #22c55e;
}
.pipe-step:first-child { border-radius: 8px 0 0 8px; }
.pipe-step:last-child  { border-radius: 0 8px 8px 0; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #0a1220;
    border-right: 1px solid #1a2f4a;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #0070cc, #0050a0);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 28px;
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: 0.9rem;
    letter-spacing: 0.5px;
    transition: all 0.2s;
    width: 100%;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #0090ff, #0060c0);
    transform: translateY(-1px);
}

/* ── Dividers ── */
hr { border-color: #1a2f4a !important; }

/* ── Slider ── */
.stSlider [data-testid="stSlider"] { padding: 0; }

/* ── Section title ── */
.section-title {
    font-size: 0.7rem;
    font-family: 'Space Mono', monospace;
    color: #4a6a8a;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin: 24px 0 12px 0;
    padding-bottom: 6px;
    border-bottom: 1px solid #1a2f4a;
}

/* ── Auth mode toggle ── */
.mode-banner {
    background: rgba(0,180,255,0.06);
    border: 1px solid rgba(0,180,255,0.2);
    border-radius: 8px;
    padding: 10px 16px;
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    color: #7ea8d4;
    margin-bottom: 20px;
}

/* Hide streamlit branding */
#MainMenu, footer { visibility: hidden; }
header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────
def arr_to_pil(arr: np.ndarray) -> Image.Image:
    """Convert numpy uint8 array to PIL Image."""
    if arr is None:
        return None
    return Image.fromarray(arr.astype(np.uint8))


def pil_to_bytes(img: Image.Image, fmt="PNG") -> bytes:
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


def img_to_b64(arr: np.ndarray) -> str:
    pil = arr_to_pil(arr)
    return base64.b64encode(pil_to_bytes(pil)).decode()


def show_image_card(arr: np.ndarray, label: str, caption: str = ""):
    st.markdown(f'<div class="img-label">{label}</div>', unsafe_allow_html=True)
    if arr is not None:
        st.image(arr_to_pil(arr), use_container_width=True, caption=caption)
    else:
        st.markdown("<div style='height:120px;display:flex;align-items:center;"
                    "justify-content:center;color:#4a6a8a;font-size:0.8rem;"
                    "font-family:Space Mono,monospace'>NOT YET GENERATED</div>",
                    unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  HEADER
# ─────────────────────────────────────────────
st.markdown("""
<div class="vc-header">
  <div class="badge">GROUP 36 · SEMESTER PROJECT · 2025</div>
  <h1>🔐 VC-MFA System</h1>
  <p>Visual Cryptography–Based Multi-Factor Authentication Demo</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  REGISTRATION & LOGIN
# ─────────────────────────────────────────────

st.markdown('<div class="section-title">🛡 User Registration & Login</div>', unsafe_allow_html=True)

tab_register, tab_login = st.tabs(["📝 Register", "🔓 Login"])

# ───────────────── REGISTER ─────────────────
with tab_register:

    reg_username = st.text_input("Username", key="reg_user")
    reg_password = st.text_input("Password", type="password", key="reg_pass")
    reg_image = st.file_uploader(
        "Upload Secret Image",
        type=["png", "jpg", "jpeg", "bmp", "webp"],
        key="reg_img"
    )

    if st.button("Create Account"):

        if not reg_username or not reg_password or not reg_image:
            st.error("All fields required.")
        else:
            db = load_db()

            if reg_username in db:
                st.error("Username already exists.")
            else:
                file_bytes = reg_image.read()

                vc = VisualCryptographyCore()
                vc.load_from_bytes(file_bytes)
                vc.convert_to_binary()
                vc.generate_shares()

                shareA_path = f"{SERVER_SHARE_DIR}/{reg_username}_shareA.png"
                template_path = f"{TEMPLATE_DIR}/{reg_username}_template.png"

                cv2.imwrite(shareA_path, vc.share1)
                cv2.imwrite(template_path, vc.binary_image)

                db[reg_username] = {
                    "password_hash": hash_password(reg_password),
                    "shareA_path": shareA_path,
                    "template_path": template_path
                }

                save_db(db)

                st.success("Account created successfully!")

                st.download_button(
                    "Download Your Share B (IMPORTANT)",
                    data=pil_to_bytes(arr_to_pil(vc.share2)),
                    file_name=f"{reg_username}_shareB.png",
                    mime="image/png"
                )


# ───────────────── LOGIN ─────────────────
with tab_login:

    login_username = st.text_input("Username", key="login_user")
    login_password = st.text_input("Password", type="password", key="login_pass")
    login_share = st.file_uploader(
        "Upload Your Share B",
        type=["png", "jpg", "jpeg", "bmp"],
        key="login_share"
    )

    if st.button("Login"):

        db = load_db()

        if login_username not in db:
            st.error("User not found.")
        else:
            user = db[login_username]

            if hash_password(login_password) != user["password_hash"]:
                st.error("Incorrect password.")
            elif not login_share:
                st.error("Please upload your Share B.")
            else:
                shareA = cv2.imread(user["shareA_path"], cv2.IMREAD_GRAYSCALE)
                template = cv2.imread(user["template_path"], cv2.IMREAD_GRAYSCALE)

                file_bytes = login_share.read()
                nparr = np.frombuffer(file_bytes, np.uint8)
                shareB = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)

                overlaid = cv2.bitwise_or(shareA, shareB)

                h, w = template.shape
                reconstructed = np.zeros((h, w), dtype=np.uint8)

                for i in range(h):
                    for j in range(w):
                        block = overlaid[i*2:i*2+2, j*2:j*2+2]
                        reconstructed[i, j] = 255 if np.mean(block) > 192 else 0

                similarity = np.sum(reconstructed == template) / template.size * 100

                if similarity >= 85:
                    st.success(f"ACCESS GRANTED — Similarity {similarity:.2f}%")
                else:
                    st.error(f"ACCESS DENIED — Similarity {similarity:.2f}%")


# ─────────────────────────────────────────────
#  SIDEBAR — settings
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    st.markdown("---")

    auth_threshold = st.slider(
        "Authentication Threshold (%)",
        min_value=50.0, max_value=99.0,
        value=85.0, step=0.5,
        help="Minimum similarity % to grant access"
    )

    random_seed = st.number_input(
        "Share Generation Seed",
        min_value=0, max_value=9999,
        value=42,
        help="Change seed to generate different share patterns"
    )

    show_binary = st.checkbox("Show Binary (B&W) Step", value=True)
    show_logs = st.checkbox("Show System Logs", value=True)

    st.markdown("---")
    st.markdown("""
    <div style='font-family:Space Mono,monospace;font-size:0.7rem;color:#4a6a8a;line-height:1.8'>
    <b style='color:#7ea8d4'>How it works:</b><br>
    1. Upload any image<br>
    2. System splits it into 2 shares<br>
    3. Each share = random noise<br>
    4. Overlay reveals the secret<br>
    5. Similarity → auth decision
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("""
    <div style='font-family:Space Mono,monospace;font-size:0.68rem;color:#4a6a8a'>
    Under supervision of<br>
    <b style='color:#7ea8d4'>Prof. Meher Gayatri</b>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  TWO-COLUMN LAYOUT
# ─────────────────────────────────────────────
left_col, right_col = st.columns([1, 2], gap="large")

with left_col:
    # ── How it works cards ──
    st.markdown('<div class="section-title">System Overview</div>', unsafe_allow_html=True)

    for num, title, desc in [
        ("01", "SHARE GENERATION", "Secret image split into 2 random-noise shares. Neither reveals anything alone."),
        ("02", "DISTRIBUTION", "Server keeps Share A. User holds Share B on their device or printed token."),
        ("03", "AUTHENTICATION", "During login, shares are overlaid. The hidden image appears — granting access."),
    ]:
        st.markdown(f"""
        <div class="step-card">
          <div class="step-num">STEP {num}</div>
          <h3>{title}</h3>
          <p>{desc}</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Upload Secret Image</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Drop any image here",
        type=["png", "jpg", "jpeg", "bmp", "webp", "tiff"],
        label_visibility="collapsed"
    )
    st.markdown(
        '<div class="upload-hint">supports PNG · JPG · BMP · WEBP · TIFF<br>'
        'works with faces, animals, plants, objects — anything</div>',
        unsafe_allow_html=True
    )

    if uploaded_file:
        st.markdown("---")
        run_btn = st.button("🔐  Run Authentication Pipeline", type="primary")
    else:
        st.markdown("---")
        st.markdown(
            '<div style="font-family:Space Mono,monospace;font-size:0.75rem;'
            'color:#4a6a8a;text-align:center;padding:10px">'
            'Upload an image to begin</div>',
            unsafe_allow_html=True
        )
        run_btn = False


with right_col:

    # ─────────────────────────────────────────
    #  STATE
    # ─────────────────────────────────────────
    if "results" not in st.session_state:
        st.session_state.results = None

    # ─────────────────────────────────────────
    #  RUN PIPELINE
    # ─────────────────────────────────────────
    if run_btn and uploaded_file:
        file_bytes = uploaded_file.read()

        # Pipeline progress animation
        st.markdown('<div class="section-title">Processing Pipeline</div>', unsafe_allow_html=True)
        steps = ["LOAD IMAGE", "BINARIZE", "GEN SHARES", "RECONSTRUCT", "AUTHENTICATE"]
        progress_placeholder = st.empty()

        results = None
        try:
            for i, step in enumerate(steps):
                # Render progress bar
                step_html = '<div class="pipeline-steps">'
                for j, s in enumerate(steps):
                    cls = "done" if j < i else ("active" if j == i else "pipe-step")
                    if j < i:
                        cls = "pipe-step done"
                    elif j == i:
                        cls = "pipe-step active"
                    else:
                        cls = "pipe-step"
                    step_html += f'<div class="{cls}">{s}</div>'
                step_html += '</div>'
                progress_placeholder.markdown(step_html, unsafe_allow_html=True)
                time.sleep(0.35)

            vc = VisualCryptographyCore()
            results = vc.run_full_pipeline(
                file_bytes,
                threshold=auth_threshold,
                seed=int(random_seed)
            )
            st.session_state.results = results

            # Mark all done
            step_html = '<div class="pipeline-steps">' + \
                ''.join(f'<div class="pipe-step done">{s}</div>' for s in steps) + \
                '</div>'
            progress_placeholder.markdown(step_html, unsafe_allow_html=True)

        except Exception as e:
            st.error(f"❌ Pipeline Error: {str(e)}")
            st.session_state.results = None

    # ─────────────────────────────────────────
    #  DISPLAY RESULTS
    # ─────────────────────────────────────────
    results = st.session_state.results

    if results is None:
        # Welcome state
        st.markdown("""
        <div style='background:#0d1a2e;border:1px dashed #1a3a5a;border-radius:14px;
                    padding:48px 32px;text-align:center;margin-top:20px'>
            <div style='font-size:3rem;margin-bottom:16px'>🔐</div>
            <div style='font-family:Syne,sans-serif;font-weight:700;font-size:1.3rem;
                        color:#e2e8f0;margin-bottom:10px'>
                Upload an image to begin
            </div>
            <div style='font-family:Space Mono,monospace;font-size:0.78rem;color:#4a6a8a;
                        line-height:1.8;max-width:420px;margin:0 auto'>
                The system will split your image into two cryptographic shares,<br>
                each appearing as random noise — then reconstruct and verify.
            </div>
        </div>
        """, unsafe_allow_html=True)

    else:
        # ── Auth result banner ──
        cls = "result-granted" if results["success"] else "result-denied"
        icon = "✅" if results["success"] else "❌"
        status = "ACCESS GRANTED" if results["success"] else "ACCESS DENIED"
        sim = results["similarity"]
        thresh_val = auth_threshold

        st.markdown(f"""
        <div class="{cls}">
            <h2>{icon} {status}</h2>
            <p>Similarity Score: <b style='color:#e2e8f0'>{sim:.2f}%</b> &nbsp;|&nbsp;
               Threshold: <b style='color:#e2e8f0'>{thresh_val:.1f}%</b> &nbsp;|&nbsp;
               {"Similarity ≥ Threshold — Identity Verified" if results["success"]
                else "Similarity < Threshold — Verification Failed"}</p>
        </div>
        """, unsafe_allow_html=True)

        # ── Metrics ──
        r = results
        h, w = r["binary"].shape
        sh, sw = r["share1"].shape
        st.markdown(f"""
        <div class="metric-row">
            <div class="metric-card">
                <div class="val">{sim:.1f}%</div>
                <div class="lbl">Similarity</div>
            </div>
            <div class="metric-card">
                <div class="val">{w}×{h}</div>
                <div class="lbl">Input Size</div>
            </div>
            <div class="metric-card">
                <div class="val">{sw}×{sh}</div>
                <div class="lbl">Share Size</div>
            </div>
            <div class="metric-card">
                <div class="val">2-of-2</div>
                <div class="lbl">VC Scheme</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="section-title">Visual Output</div>', unsafe_allow_html=True)

        # ── Image grid ──
        # Row 1: Original → Binary → (spacer)
        if show_binary:
            c1, c2, c3 = st.columns(3)
            with c1:
                show_image_card(r["original"], "ORIGINAL IMAGE", "Loaded & grayscaled")
            with c2:
                show_image_card(r["binary"], "BINARY (OTSU)", "Auto-threshold B&W")
            with c3:
                show_image_card(r["reconstructed"], "RECONSTRUCTED", "After overlay — secret revealed")
        else:
            c1, c2 = st.columns(2)
            with c1:
                show_image_card(r["original"], "ORIGINAL IMAGE", "Loaded & grayscaled")
            with c2:
                show_image_card(r["reconstructed"], "RECONSTRUCTED", "After overlay — secret revealed")

        st.markdown('<div class="section-title">Cryptographic Shares</div>',
                    unsafe_allow_html=True)

        # Row 2: Share1 + Share2 + overlay explanation
        cs1, cs2, cs3 = st.columns([1, 1, 1])
        with cs1:
            show_image_card(r["share1"], "SHARE A — SERVER",
                            "Stored on server · looks like noise")
        with cs2:
            show_image_card(r["share2"], "SHARE B — USER",
                            "Held by user · looks like noise")
        with cs3:
            st.markdown('<div class="img-label">OVERLAY LOGIC</div>', unsafe_allow_html=True)
            st.markdown("""
            <div style='background:#050a10;border:1px solid #1a2f4a;border-radius:10px;
                        padding:20px;font-family:Space Mono,monospace;font-size:0.72rem;
                        color:#7ea8d4;line-height:2.2;text-align:center'>
                <div style='font-size:1.5rem'>🖼️</div>
                <div style='color:#4a6a8a'>Share A (noise)</div>
                <div style='color:#00b4ff;font-size:1.1rem'>⊕ OR</div>
                <div style='color:#4a6a8a'>Share B (noise)</div>
                <div style='color:#22c55e;font-size:1.1rem'>↓</div>
                <div style='color:#e2e8f0'>Secret Revealed</div>
                <hr style='border-color:#1a2f4a;margin:10px 0'>
                <div style='color:#4a6a8a;font-size:0.65rem'>
                Black pixel → identical patterns<br>
                White pixel → complementary patterns
                </div>
            </div>
            """, unsafe_allow_html=True)

        # ── Downloads ──
        st.markdown('<div class="section-title">Download Outputs</div>',
                    unsafe_allow_html=True)
        dc1, dc2, dc3, dc4 = st.columns(4)

        def make_download(arr, label, filename, col):
            with col:
                pil = arr_to_pil(arr)
                buf = io.BytesIO()
                pil.save(buf, format="PNG")
                st.download_button(
                    label=f"⬇ {label}",
                    data=buf.getvalue(),
                    file_name=filename,
                    mime="image/png",
                    use_container_width=True
                )

        make_download(r["share1"], "Share A", "server_share.png", dc1)
        make_download(r["share2"], "Share B", "user_share.png", dc2)
        make_download(r["reconstructed"], "Reconstructed", "reconstructed.png", dc3)
        make_download(r["binary"], "Binary", "binary.png", dc4)

        # ── Logs ──
        if show_logs and r["logs"]:
            st.markdown('<div class="section-title">System Log</div>',
                        unsafe_allow_html=True)
            log_html = '<div class="log-terminal">'
            for line in r["logs"]:
                log_html += f'<div class="log-line">{line}</div>'
            log_html += '</div>'
            st.markdown(log_html, unsafe_allow_html=True)

        # ── Auth simulation section ──
        st.markdown('<div class="section-title">🔑 Authentication Simulation</div>',
                    unsafe_allow_html=True)
        st.markdown("""
        <div class="mode-banner">
        SCENARIO: User uploads their Share B during login.
        Server retrieves its Share A. System overlays both → verifies identity.
        </div>
        """, unsafe_allow_html=True)

        sim_tab1, sim_tab2 = st.tabs(["✅ Valid User (correct share)", "❌ Attacker (tampered share)"])

        with sim_tab1:
            st.markdown("""
            <div style='background:rgba(34,197,94,0.07);border:1px solid rgba(34,197,94,0.2);
                        border-radius:10px;padding:16px 20px;font-size:0.82rem;color:#94a3b8;
                        font-family:Space Mono,monospace;line-height:2'>
            <b style='color:#22c55e'>→ Correct Share B uploaded</b><br>
            Server Share A + User Share B = <b style='color:#e2e8f0'>Original image reconstructed</b><br>
            Similarity: <b style='color:#22c55e'>{:.2f}%</b> ≥ Threshold {:.1f}% → <b style='color:#22c55e'>ACCESS GRANTED ✅</b>
            </div>
            """.format(results["similarity"], auth_threshold), unsafe_allow_html=True)

        with sim_tab2:
            st.markdown(
                '<p style="font-family:Space Mono,monospace;font-size:0.78rem;color:#7ea8d4">'
                'Upload a <b>different / tampered</b> share to simulate an attacker:</p>',
                unsafe_allow_html=True
            )
            attacker_file = st.file_uploader(
                "Upload wrong share", type=["png", "jpg", "jpeg", "bmp"],
                key="attacker_upload", label_visibility="collapsed"
            )
            if attacker_file:
                if st.button("🔴 Test Attacker Login", key="attacker_btn"):
                    try:
                        atk_bytes = attacker_file.read()
                        vc_atk = VisualCryptographyCore()
                        vc_atk.load_from_bytes(atk_bytes)
                        vc_atk.convert_to_binary()
                        vc_atk.generate_shares(seed=int(random_seed))
                        vc_atk.reconstruct_image()

                        # Compare attacker's reconstructed vs original binary
                        orig_bin = results["binary"]
                        atk_rec = vc_atk.reconstructed
                        if atk_rec.shape != orig_bin.shape:
                            atk_rec = cv2.resize(
                                atk_rec,
                                (orig_bin.shape[1], orig_bin.shape[0]),
                                interpolation=cv2.INTER_NEAREST
                            )
                        matching = np.sum(atk_rec == orig_bin)
                        atk_sim = (matching / orig_bin.size) * 100
                        atk_success = atk_sim >= auth_threshold

                        if atk_success:
                            st.warning(f"⚠️ Similarity {atk_sim:.2f}% — coincidentally above threshold! (unlikely in practice)")
                        else:
                            st.markdown(f"""
                            <div style='background:rgba(239,68,68,0.07);border:1px solid rgba(239,68,68,0.25);
                                        border-radius:10px;padding:16px 20px;font-size:0.82rem;
                                        color:#94a3b8;font-family:Space Mono,monospace;line-height:2'>
                            <b style='color:#ef4444'>→ Wrong share detected</b><br>
                            Reconstructed image doesn't match stored secret<br>
                            Similarity: <b style='color:#ef4444'>{atk_sim:.2f}%</b> &lt; Threshold {auth_threshold:.1f}%
                            → <b style='color:#ef4444'>ACCESS DENIED ❌</b>
                            </div>
                            """, unsafe_allow_html=True)
                    except Exception as e:
                        st.error(f"Error: {str(e)}")


# ─────────────────────────────────────────────
#  FOOTER
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style='text-align:center;font-family:Space Mono,monospace;font-size:0.7rem;
            color:#4a6a8a;padding:10px 0;line-height:2'>
VC-MFA System · Group 36 · Mohammad Affaan · K.Rishabh Kaushal · S.Nikhil Reddy · Aditya Dey<br>
Under supervision of Prof. Meher Gayatri
</div>
""", unsafe_allow_html=True)
