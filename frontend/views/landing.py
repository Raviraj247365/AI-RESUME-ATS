import streamlit as st
import streamlit.components.v1 as components


def render():
    st.markdown("""
    <style>
    .stApp {
        background: #F4F1EA;
        color: #141B2D;
    }

    .block-container {
        padding-top: 2rem;
        max-width: 1200px;
    }

    .hero-cta-caption {
        color: #647084;
        text-align: center;
        font-size: 0.9rem;
        margin-top: 0.5rem;
    }

    .feature-card {
        background: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 16px;
        padding: 1.4rem;
        min-height: 190px;
        box-shadow: 0 6px 22px rgba(20, 27, 45, 0.05);
    }

    .feature-card h3 {
        color: #141B2D;
        font-size: 1.1rem;
    }

    .feature-card p {
        color: #647084;
        line-height: 1.6;
    }

    div.stButton > button[kind="primary"] {
        background: #FF5A4E;
        color: #141B2D;
        border: none;
        border-radius: 10px;
        font-weight: 700;
        min-height: 48px;
    }

    div.stButton > button[kind="primary"]:hover {
        background: #E94B40;
        color: #FFFFFF;
    }
    </style>
    """, unsafe_allow_html=True)

    # Three.js 3D hero section
    components.html(
        r"""
        <!DOCTYPE html>
        <html>
        <head>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            * { box-sizing: border-box; }

            body {
                margin: 0;
                overflow: hidden;
                font-family: Arial, sans-serif;
                background: #141B2D;
            }

            .hero {
                width: 100%;
                height: 430px;
                position: relative;
                overflow: hidden;
                border-radius: 22px;
                background:
                    radial-gradient(ellipse at 70% 45%, #25334D 0%, #141B2D 65%);
                border: 1px solid rgba(255,255,255,0.1);
            }

            #scene {
                position: absolute;
                inset: 0;
                width: 100%;
                height: 100%;
            }

            .hero-content {
                position: absolute;
                z-index: 2;
                left: 7%;
                top: 50%;
                transform: translateY(-50%);
                width: 55%;
                pointer-events: none;
            }

            .eyebrow {
                color: #FF8B82;
                font-size: 12px;
                font-weight: 700;
                letter-spacing: 3px;
                margin-bottom: 18px;
            }

            h1 {
                color: #F4F1EA;
                font-size: clamp(34px, 5vw, 58px);
                line-height: 1.08;
                margin: 0 0 18px;
                font-weight: 800;
            }

            h1 span { color: #FF5A4E; }

            .subtitle {
                color: #B9C2D0;
                font-size: 15px;
                line-height: 1.7;
                max-width: 430px;
            }

            .visual-label {
                position: absolute;
                right: 5%;
                bottom: 22px;
                color: rgba(244,241,234,0.55);
                font-size: 10px;
                letter-spacing: 2px;
                z-index: 2;
            }

            @media (max-width: 650px) {
                .hero { height: 390px; }
                .hero-content {
                    left: 7%;
                    width: 86%;
                    top: 42%;
                }
                .subtitle { max-width: 300px; }
                .visual-label { display: none; }
            }

            @media (prefers-reduced-motion: reduce) {
                .hero { scroll-behavior: auto; }
            }
        </style>
        </head>
        <body>
        <div class="hero">
            <div id="scene"></div>

            <div class="hero-content">
                <div class="eyebrow">AI-POWERED CAREER INTELLIGENCE</div>
                <h1>Make Your Resume<br>Stand <span>Out.</span></h1>
                <div class="subtitle">
                    Understand your ATS score, validate your skills
                    and discover exactly how to improve your resume.
                </div>
            </div>

            <div class="visual-label">INTELLIGENCE ? ANALYSIS ? GROWTH</div>
        </div>

        <script type="module">
        import * as THREE from
        "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js";

        const container = document.getElementById("scene");
        const scene = new THREE.Scene();

        const camera = new THREE.PerspectiveCamera(
            45,
            container.clientWidth / container.clientHeight,
            0.1,
            100
        );

        camera.position.z = 8;

        const renderer = new THREE.WebGLRenderer({
            alpha: true,
            antialias: true
        });

        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        renderer.setSize(container.clientWidth, container.clientHeight);
        container.appendChild(renderer.domElement);

        const group = new THREE.Group();
        group.position.set(2.0, 0, 0);
        scene.add(group);

        // Main particle sphere
        const sphereGeometry = new THREE.SphereGeometry(1.65, 55, 40);
        const particleMaterial = new THREE.PointsMaterial({
            color: 0xFF8B82,
            size: 0.025,
            transparent: true,
            opacity: 0.85,
            blending: THREE.AdditiveBlending
        });

        const sphere = new THREE.Points(
            sphereGeometry,
            particleMaterial
        );
        group.add(sphere);

        // Wireframe outer sphere
        const wireGeometry = new THREE.SphereGeometry(1.72, 24, 18);
        const wireMaterial = new THREE.MeshBasicMaterial({
            color: 0x6D91B5,
            wireframe: true,
            transparent: true,
            opacity: 0.13
        });

        const wireSphere = new THREE.Mesh(wireGeometry, wireMaterial);
        group.add(wireSphere);

        // Floating orbital rings
        const ringMaterial = new THREE.MeshBasicMaterial({
            color: 0xFF5A4E,
            transparent: true,
            opacity: 0.55
        });

        const ring1 = new THREE.Mesh(
            new THREE.TorusGeometry(2.15, 0.012, 8, 120),
            ringMaterial
        );
        ring1.rotation.x = 1.1;
        ring1.rotation.y = 0.35;
        group.add(ring1);

        const ring2 = new THREE.Mesh(
            new THREE.TorusGeometry(2.35, 0.009, 8, 120),
            new THREE.MeshBasicMaterial({
                color: 0xB8C7DA,
                transparent: true,
                opacity: 0.3
            })
        );
        ring2.rotation.x = 0.7;
        ring2.rotation.y = -0.5;
        group.add(ring2);

        // Small floating accent particles
        const dotGeometry = new THREE.BufferGeometry();
        const dotPositions = [];

        for (let i = 0; i < 140; i++) {
            dotPositions.push(
                (Math.random() - 0.5) * 7,
                (Math.random() - 0.5) * 5,
                (Math.random() - 0.5) * 3
            );
        }

        dotGeometry.setAttribute(
            "position",
            new THREE.Float32BufferAttribute(dotPositions, 3)
        );

        const dots = new THREE.Points(
            dotGeometry,
            new THREE.PointsMaterial({
                color: 0xF4F1EA,
                size: 0.018,
                transparent: true,
                opacity: 0.5
            })
        );

        scene.add(dots);

        let mouseX = 0;
        let mouseY = 0;

        container.addEventListener("pointermove", (event) => {
            const rect = container.getBoundingClientRect();
            mouseX = ((event.clientX - rect.left) / rect.width - 0.5);
            mouseY = ((event.clientY - rect.top) / rect.height - 0.5);
        });

        container.addEventListener("pointerleave", () => {
            mouseX = 0;
            mouseY = 0;
        });

        const reducedMotion = window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches;

        function animate() {
            requestAnimationFrame(animate);

            if (!reducedMotion) {
                group.rotation.y += 0.0025;
                sphere.rotation.y += 0.001;
                ring1.rotation.z += 0.002;
                ring2.rotation.z -= 0.0015;

                group.rotation.x +=
                    (mouseY * 0.18 - group.rotation.x) * 0.025;

                group.rotation.y +=
                    (mouseX * 0.18) * 0.025;

                dots.rotation.y += 0.0003;
            }

            renderer.render(scene, camera);
        }

        animate();

        const resizeObserver = new ResizeObserver(() => {
            const width = container.clientWidth;
            const height = container.clientHeight;

            camera.aspect = width / height;
            camera.updateProjectionMatrix();
            renderer.setSize(width, height);
        });

        resizeObserver.observe(container);
        </script>
        </body>
        </html>
        """,
        height=450,
        scrolling=False
    )

    # Native Streamlit CTA
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        if st.button(
            "Start Analyzing Your Resume",
            type="primary",
            use_container_width=True
        ):
            st.session_state.current_view = "scorer"
            st.rerun()

    st.markdown(
        "<p class='hero-cta-caption'>Upload your resume and discover "
        "opportunities to improve it.</p>",
        unsafe_allow_html=True
    )

    st.markdown("<div style='height:35px'></div>", unsafe_allow_html=True)

    st.markdown("## Everything you need to improve your resume")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>ATS Score Analysis</h3>
            <p>Understand your resume performance across five
            important scoring dimensions.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>Skill Validation</h3>
            <p>Find out whether your claimed skills are supported
            by projects and experience.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="feature-card">
            <h3>Job Description Matching</h3>
            <p>Compare your resume against a job description
            and identify relevant keywords.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:35px'></div>", unsafe_allow_html=True)

    st.markdown("## How it works")

    step1, step2, step3 = st.columns(3)

    with step1:
        st.markdown("**01 ? Upload**")
        st.caption("Upload your PDF, DOC or DOCX resume.")

    with step2:
        st.markdown("**02 ? Analyze**")
        st.caption("Run the ATS and skill analysis.")

    with step3:
        st.markdown("**03 ? Improve**")
        st.caption("Use actionable feedback to strengthen your resume.")
