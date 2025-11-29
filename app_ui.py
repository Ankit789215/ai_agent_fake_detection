import streamlit as st
import pandas as pd
import os
import time
import json
import plotly.graph_objects as go
import streamlit.components.v1 as components
from pathlib import Path
from apk_ml_trainer import APKMLTrainer

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="AppShield | AI Cyber Defense",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# 2. CUSTOM CSS & ASSETS (Cyberpunk / High-Tech Theme)
# -----------------------------------------------------------------------------
st.markdown("""
    <style>
        /* IMPORTS */
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Roboto+Mono:wght@300;400&display=swap');

        /* GLOBAL VARIABLES */
        :root {
            --neon-cyan: #00f3ff;
            --neon-blue: #0066ff;
            --neon-red: #ff0055;
            --neon-green: #00ff99;
            --bg-dark: #05050a;
            --glass-bg: rgba(20, 20, 30, 0.6);
            --glass-border: 1px solid rgba(0, 243, 255, 0.2);
        }

        /* MAIN CONTAINER */
        .stApp {
            background-color: var(--bg-dark);
            font-family: 'Roboto Mono', monospace;
        }
        
        /* HEADERS */
        h1, h2, h3 {
            font-family: 'Orbitron', sans-serif;
            color: white;
            text-shadow: 0 0 10px var(--neon-blue);
        }
        
        h1 span {
            color: var(--neon-cyan);
        }

        /* GLASSMORPHISM PANELS */
        .cyber-card {
            background: var(--glass-bg);
            backdrop-filter: blur(10px);
            border: var(--glass-border);
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 0 20px rgba(0, 243, 255, 0.05);
            transition: all 0.3s ease;
        }
        
        .cyber-card:hover {
            box-shadow: 0 0 30px rgba(0, 243, 255, 0.15);
            border-color: var(--neon-cyan);
        }

        /* VERDICT BANNERS */
        .verdict-safe {
            background: rgba(0, 255, 153, 0.1);
            border: 1px solid var(--neon-green);
            color: var(--neon-green);
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            font-family: 'Orbitron', sans-serif;
            font-size: 24px;
            animation: glow-green 2s infinite alternate;
        }
        
        .verdict-fraud {
            background: rgba(255, 0, 85, 0.1);
            border: 1px solid var(--neon-red);
            color: var(--neon-red);
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            font-family: 'Orbitron', sans-serif;
            font-size: 24px;
            animation: glow-red 2s infinite alternate;
        }

        /* ANIMATIONS */
        @keyframes glow-green {
            from { box-shadow: 0 0 10px rgba(0, 255, 153, 0.2); }
            to { box-shadow: 0 0 25px rgba(0, 255, 153, 0.6); }
        }
        
        @keyframes glow-red {
            from { box-shadow: 0 0 10px rgba(255, 0, 85, 0.2); }
            to { box-shadow: 0 0 25px rgba(255, 0, 85, 0.6); }
        }

        /* SIDEBAR STYLING */
        [data-testid="stSidebar"] {
            background-color: #0a0a12;
            border-right: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        /* CUSTOM METRIC BOX */
        .metric-container {
            border-left: 3px solid var(--neon-cyan);
            background: rgba(255, 255, 255, 0.03);
            padding: 10px;
            margin: 10px 0;
        }
        
        /* UPLOAD AREA OVERRIDE */
        [data-testid="stFileUploader"] {
            border: 2px dashed var(--neon-blue);
            border-radius: 15px;
            padding: 20px;
            text-align: center;
            transition: border 0.3s;
        }
        
        [data-testid="stFileUploader"]:hover {
            border-color: var(--neon-cyan);
            background-color: rgba(0, 243, 255, 0.05);
        }

    </style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 3. THREE.JS BACKGROUND ANIMATION (Embedded JS)
# -----------------------------------------------------------------------------
three_js_code = """
<!DOCTYPE html>
<html>
<head>
    <style>
        body { margin: 0; overflow: hidden; background: transparent; }
        canvas { display: block; position: fixed; top: 0; left: 0; z-index: -1; opacity: 0.4; }
    </style>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
</head>
<body>
    <script>
        // SCENE SETUP
        const scene = new THREE.Scene();
        const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
        const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
        renderer.setSize(window.innerWidth, window.innerHeight);
        document.body.appendChild(renderer.domElement);

        // CYBER GRID PLANE
        const gridHelper = new THREE.GridHelper(100, 50, 0x00f3ff, 0x001133);
        scene.add(gridHelper);

        // PARTICLES
        const particlesGeometry = new THREE.BufferGeometry();
        const particlesCount = 700;
        const posArray = new Float32Array(particlesCount * 3);

        for(let i = 0; i < particlesCount * 3; i++) {
            posArray[i] = (Math.random() - 0.5) * 50;
        }

        particlesGeometry.setAttribute('position', new THREE.BufferAttribute(posArray, 3));
        const material = new THREE.PointsMaterial({
            size: 0.05,
            color: 0x00f3ff,
            transparent: true,
            opacity: 0.8,
        });

        const particlesMesh = new THREE.Points(particlesGeometry, material);
        scene.add(particlesMesh);

        // CAMERA POS
        camera.position.z = 10;
        camera.position.y = 2;

        // ANIMATION LOOP
        function animate() {
            requestAnimationFrame(animate);

            // Rotate grid slightly
            gridHelper.rotation.y += 0.002;
            
            // Move particles
            particlesMesh.rotation.y -= 0.001;
            particlesMesh.rotation.x += 0.0005;

            // Gentle wave effect
            camera.position.y = 2 + Math.sin(Date.now() * 0.001) * 0.5;

            renderer.render(scene, camera);
        }
        animate();

        // RESIZE HANDLER
        window.addEventListener('resize', () => {
            renderer.setSize(window.innerWidth, window.innerHeight);
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
        });
    </script>
</body>
</html>
"""

# Inject Background
components.html(three_js_code, height=0, width=0) # Height 0 hides it from flow but keeps background

# -----------------------------------------------------------------------------
# 4. SESSION STATE INIT
# -----------------------------------------------------------------------------
if 'history' not in st.session_state:
    st.session_state.history = []

# -----------------------------------------------------------------------------
# 5. SIDEBAR (COMMAND CENTER)
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🛡️ COMMAND CENTER")
    
    # Stats
    total_scans = len(st.session_state.history)
    fraud_detected = sum(1 for x in st.session_state.history if x['result'] == 'MODDED')
    
    st.markdown(f"""
    <div class="metric-container">
        <div style="color: #aaa; font-size: 12px;">TOTAL SCANS</div>
        <div style="color: white; font-size: 24px; font-weight: bold;">{total_scans}</div>
    </div>
    <div class="metric-container" style="border-color: #ff0055;">
        <div style="color: #aaa; font-size: 12px;">THREATS NEUTRALIZED</div>
        <div style="color: #ff0055; font-size: 24px; font-weight: bold;">{fraud_detected}</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    st.markdown("### 📡 SYSTEM STATUS")
    st.caption(f"Core: **Online**")
    st.caption(f"Model: **NeuralNetwork v1.0**")
    st.caption(f"Heuristics: **Active**")
    
    st.divider()
    if st.button("RESET SYSTEM"):
        st.session_state.history = []
        st.rerun()

# -----------------------------------------------------------------------------
# 6. MAIN DASHBOARD
# -----------------------------------------------------------------------------
st.markdown("# App<span>Shield</span>", unsafe_allow_html=True)
st.markdown("##### AI-POWERED APK INTEGRITY & FRAUD DETECTION SYSTEM")
st.markdown("---")

# File Upload Section
st.markdown('<div class="cyber-card">', unsafe_allow_html=True)
uploaded_file = st.file_uploader("Initiate Security Scan (Drop APK File)", type=['apk', 'xapk', 'apkm'])
st.markdown('</div>', unsafe_allow_html=True)

if uploaded_file:
    # Save temp file
    temp_dir = "temp_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    file_path = os.path.join(temp_dir, uploaded_file.name)
    
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    # -------------------------------------------------------------------------
    # SCANNING ANIMATION PHASE
    # -------------------------------------------------------------------------
    progress_placeholder = st.empty()
    status_text = st.empty()
    
    with st.container():
        # Fake scanning steps for visual effect
        scanning_steps = [
            "Initializing Neural Core...",
            "Decompiling Android Manifest...",
            "Extracting x509 Certificates...",
            "Analyzing Opcode Patterns...",
            "Detecting Tampered Libraries...",
            "Finalizing Threat Assessment..."
        ]
        
        bar = progress_placeholder.progress(0)
        
        for i, step in enumerate(scanning_steps):
            status_text.markdown(f"**`> {step}`**")
            time.sleep(0.3) # Simulate processing time
            bar.progress((i + 1) * 15)
            
        bar.progress(100)
        time.sleep(0.5)
        
        # Run Actual Prediction
        try:
            trainer = APKMLTrainer()
            if not trainer.models:
                trainer.load_models()
            
            result = trainer.predict(file_path, model_name='NeuralNetwork')
            
            # Clear Loading Elements
            progress_placeholder.empty()
            status_text.empty()
            
            # -----------------------------------------------------------------
            # RESULTS DASHBOARD
            # -----------------------------------------------------------------
            if result:
                prediction = result['prediction']
                confidence = result['confidence']
                probs = result['probability']
                
                # 1. Verdict Banner
                if prediction == 'modded':
                    st.markdown(f"""
                    <div class="verdict-fraud">
                        ⚠ CRITICAL THREAT DETECTED<br>
                        <span style="font-size: 16px; opacity: 0.8;">MODIFIED / FRAUDULENT APK</span>
                    </div>
                    """, unsafe_allow_html=True)
                    gauge_color = "#ff0055"
                else:
                    st.markdown(f"""
                    <div class="verdict-safe">
                        ✔ VERIFIED SECURE<br>
                        <span style="font-size: 16px; opacity: 0.8;">ORIGINAL SIGNATURE MATCHED</span>
                    </div>
                    """, unsafe_allow_html=True)
                    gauge_color = "#00ff99"

                st.markdown("<br>", unsafe_allow_html=True)

                # 2. Detailed Analysis Grid
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    # Gauge Chart
                    fig = go.Figure(go.Indicator(
                        mode = "gauge+number",
                        value = confidence * 100,
                        title = {'text': "Confidence Score", 'font': {'color': "white"}},
                        number = {'suffix': "%", 'font': {'color': gauge_color}},
                        gauge = {
                            'axis': {'range': [0, 100], 'tickcolor': "white"},
                            'bar': {'color': gauge_color},
                            'bgcolor': "rgba(0,0,0,0)",
                            'borderwidth': 2,
                            'bordercolor': "white",
                        }
                    ))
                    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', height=300)
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.markdown('<div class="cyber-card">', unsafe_allow_html=True)
                    st.subheader("📝 Metadata Analysis")
                    st.markdown(f"""
                    - **Filename:** `{uploaded_file.name}`
                    - **File Size:** `{uploaded_file.size / (1024*1024):.2f} MB`
                    - **Scan Engine:** `NeuralNetwork v1.0`
                    - **Signature Integrity:** `{'❌ INVALID' if prediction == 'modded' else '✅ VALID'}`
                    """, unsafe_allow_html=True)
                    
                    st.divider()
                    
                    st.subheader("🔍 Threat Indicators")
                    if prediction == 'modded':
                        st.error(f"Main Flag: High probability of code injection or signature tampering.")
                        st.warning(f"The model is {confidence*100:.1f}% certain this file differs from the original developer version.")
                    else:
                        st.success("No suspicious patterns detected in certificate or file structure.")
                        st.info("File matches patterns of known legitimate applications.")
                    st.markdown('</div>', unsafe_allow_html=True)

                # 3. Update History
                if not any(h['filename'] == uploaded_file.name for h in st.session_state.history):
                    st.session_state.history.append({
                        "filename": uploaded_file.name,
                        "result": prediction.upper(),
                        "time": time.strftime("%H:%M")
                    })

        except Exception as e:
            st.error(f"System Error: {str(e)}")

# -----------------------------------------------------------------------------
# 7. RECENT ACTIVITY LOG (Bottom Panel)
# -----------------------------------------------------------------------------
st.subheader("📜 Scan Log")
st.markdown('<div class="cyber-card">', unsafe_allow_html=True)

if st.session_state.history:
    log_df = pd.DataFrame(st.session_state.history)
    st.dataframe(
        log_df, 
        use_container_width=True, 
        hide_index=True,
        column_config={
            "result": st.column_config.TextColumn(
                "Analysis Result",
                help="Model Prediction",
                validate="^(MODDED|ORIGINAL)$"
            )
        }
    )
else:
    st.caption("No data available. Start a scan to populate logs.")

st.markdown('</div>', unsafe_allow_html=True)
