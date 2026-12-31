
import streamlit as st
import sys
from pathlib import Path

# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

sys.path.insert(0, str(Path(__file__).parent.parent))

st.set_page_config(
    page_title="ATS Resume Scorer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

for key, default in [
    ("access_token", None),
    ("refresh_token", None),
    ("user_id", None),
    ("user_email", None),
    ("auth_error", None),
    ("auth_info", None),
]:
    if key not in st.session_state:
        st.session_state[key] = default

if "current_view" not in st.session_state:
    st.session_state.current_view = "landing"

# --------------------------------------------------
# SUPABASE CLIENT
# --------------------------------------------------

from frontend.services import supabase_client

# --------------------------------------------------
# GOOGLE OAUTH CALLBACK
# --------------------------------------------------

if not st.session_state.access_token and "code" in st.query_params:

    result = supabase_client.exchange_code_for_session(
        st.query_params["code"]
    )

    st.query_params.clear()

    if "error" in result:
        st.session_state.auth_error = (
            f"Google sign-in failed: {result['error']}"
        )
    else:
        st.session_state.access_token = result["access_token"]
        st.session_state.refresh_token = result["refresh_token"]
        st.session_state.user_id = result["user_id"]
        st.session_state.user_email = result["email"]
        st.rerun()

# --------------------------------------------------
# LOAD CUSTOM CSS
# --------------------------------------------------

def load_css():
    css_path = (
        Path(__file__).parent
        / "assets"
        / "styles.css"
    )

    try:
        with open(css_path, "r", encoding="utf-8") as file:
            return f"<style>{file.read()}</style>"
    except FileNotFoundError:
        return ""


st.markdown(
    load_css(),
    unsafe_allow_html=True,
)

# --------------------------------------------------
# LOGIN ACCESSIBILITY + PASSWORD EYE FIX
# --------------------------------------------------

st.markdown(
    """
    <style>

    /* Login labels */
    [data-testid="stSidebar"] [data-testid="stTextInput"] label {
        color: #FFFFFF !important;
        font-weight: 600 !important;
        opacity: 1 !important;
    }

    /* Input fields */
    [data-testid="stSidebar"] [data-testid="stTextInput"] input {
        background-color: #FFFFFF !important;
        color: #141B2D !important;
        -webkit-text-fill-color: #141B2D !important;
        border: 1px solid #AAB2BF !important;
        font-weight: 500 !important;
        opacity: 1 !important;
    }

    /* Placeholders */
    [data-testid="stSidebar"] [data-testid="stTextInput"] input::placeholder {
        color: #475467 !important;
        -webkit-text-fill-color: #475467 !important;
        opacity: 1 !important;
        font-weight: 500 !important;
    }

    /* Password visibility button - keep it visible */
    [data-testid="stSidebar"] [data-testid="stTextInput"] button {
        color: #141B2D !important;
        background: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }

    /* Eye icon SVG */
    [data-testid="stSidebar"] [data-testid="stTextInput"] button svg {
        color: #141B2D !important;
        stroke: #141B2D !important;
        fill: none !important;
        opacity: 1 !important;
        visibility: visible !important;
        width: 1.2rem !important;
        height: 1.2rem !important;
    }

    /* Eye icon hover */
    [data-testid="stSidebar"] [data-testid="stTextInput"] button:hover svg {
        color: #FF5A4E !important;
        stroke: #FF5A4E !important;
    }

    /* Sign in and create account buttons */
    [data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button {
        background-color: #FF5A4E !important;
        color: #FFFFFF !important;
        border: 1px solid #FF5A4E !important;
        font-weight: 700 !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button p,
    [data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button span {
        color: #FFFFFF !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button:hover {
        background-color: #E84940 !important;
        border-color: #E84940 !important;
    }

    /* Google OAuth button */
    [data-testid="stSidebar"] [data-testid="stLinkButton"] a {
        background-color: #FF5A4E !important;
        color: #FFFFFF !important;
        border: 1px solid #FF5A4E !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        opacity: 1 !important;
        text-decoration: none !important;
    }

    [data-testid="stSidebar"] [data-testid="stLinkButton"] a p,
    [data-testid="stSidebar"] [data-testid="stLinkButton"] a span {
        color: #FFFFFF !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [data-testid="stLinkButton"] a:hover {
        background-color: #E84940 !important;
        border-color: #E84940 !important;
    }

    /* Sign in / Sign up tabs */
    [data-testid="stSidebar"] [data-testid="stTabs"] button {
        color: #FFFFFF !important;
        font-weight: 600 !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [data-testid="stTabs"] button p {
        color: #FFFFFF !important;
    }

    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("## Navigation")

    if st.button(
        "🏠 Home",
        use_container_width=True,
        type=(
            "primary"
            if st.session_state.current_view == "landing"
            else "secondary"
        ),
    ):
        st.session_state.current_view = "landing"
        st.rerun()

    if st.button(
        "🎯 ATS Scorer",
        use_container_width=True,
        type=(
            "primary"
            if st.session_state.current_view == "scorer"
            else "secondary"
        ),
    ):
        st.session_state.current_view = "scorer"
        st.rerun()

    if st.button(
        "📊 History",
        use_container_width=True,
        type=(
            "primary"
            if st.session_state.current_view == "history"
            else "secondary"
        ),
    ):
        st.session_state.current_view = "history"
        st.rerun()

    if st.button(
        "📚 Resources",
        use_container_width=True,
        type=(
            "primary"
            if st.session_state.current_view == "resources"
            else "secondary"
        ),
    ):
        st.session_state.current_view = "resources"
        st.rerun()

    st.markdown("---")
    st.markdown("### 👤 Account")

    # --------------------------------------------------
    # SIGNED-IN USER
    # --------------------------------------------------

    if st.session_state.access_token:

        st.caption(
            f"Signed in as **{st.session_state.user_email}**"
        )

        if st.button(
            "Sign out",
            use_container_width=True,
        ):
            supabase_client.sign_out()

            for key in (
                "access_token",
                "refresh_token",
                "user_id",
                "user_email",
            ):
                st.session_state[key] = None

            st.rerun()

    # --------------------------------------------------
    # SIGNED-OUT USER
    # --------------------------------------------------

    else:

        if st.session_state.auth_error:
            st.error(st.session_state.auth_error)
            st.session_state.auth_error = None

        if st.session_state.auth_info:
            st.info(st.session_state.auth_info)
            st.session_state.auth_info = None

        tab_in, tab_up = st.tabs(
            ["Sign in", "Sign up"]
        )

        # ----------------------------------------------
        # SIGN IN
        # ----------------------------------------------

        with tab_in:

            with st.form(
                "signin_form",
                clear_on_submit=False,
            ):

                email = st.text_input(
                    "Email",
                    placeholder="Please enter your email",
                    key="signin_email",
                )

                password = st.text_input(
                    "Password",
                    placeholder="Please enter your password",
                    type="password",
                    key="signin_pw",
                )

                submitted = st.form_submit_button(
                    "Sign in",
                    use_container_width=True,
                )

            if submitted:

                result = supabase_client.sign_in_with_password(
                    email,
                    password,
                )

                if "error" in result:
                    st.session_state.auth_error = result["error"]
                else:
                    st.session_state.access_token = result["access_token"]
                    st.session_state.refresh_token = result["refresh_token"]
                    st.session_state.user_id = result["user_id"]
                    st.session_state.user_email = result["email"]

                st.rerun()

        # ----------------------------------------------
        # SIGN UP
        # ----------------------------------------------

        with tab_up:

            with st.form(
                "signup_form",
                clear_on_submit=False,
            ):

                email_up = st.text_input(
                    "Email",
                    placeholder="Please enter your email",
                    key="signup_email",
                )

                password_up = st.text_input(
                    "Password (min 6 chars)",
                    placeholder="Please enter your password",
                    type="password",
                    key="signup_pw",
                )

                submitted_up = st.form_submit_button(
                    "Create account",
                    use_container_width=True,
                )

            if submitted_up:

                result = supabase_client.sign_up_with_password(
                    email_up,
                    password_up,
                )

                if "error" in result:
                    st.session_state.auth_error = result["error"]

                elif result.get("pending_confirmation"):
                    st.session_state.auth_info = (
                        f"Check your inbox — confirmation email sent to "
                        f"{result['email']}."
                    )

                else:
                    st.session_state.access_token = result["access_token"]
                    st.session_state.refresh_token = result["refresh_token"]
                    st.session_state.user_id = result["user_id"]
                    st.session_state.user_email = result["email"]

                st.rerun()

        # ----------------------------------------------
        # GOOGLE OAUTH
        # ----------------------------------------------

        st.markdown(
            """
            <div style="
                text-align:center;
                margin:12px 0;
                color:#CBD5E1;
                font-weight:500;
            ">
                or
            </div>
            """,
            unsafe_allow_html=True,
        )

        oauth = supabase_client.google_oauth_url()

        if "error" in oauth:

            st.caption(
                f"Google sign-in unavailable: {oauth['error']}"
            )

        else:

            st.link_button(
                "Continue with Google",
                url=oauth["url"],
                use_container_width=True,
                type="primary",
                icon=":material/login:",
            )

# --------------------------------------------------
# MAIN PAGE ROUTING
# --------------------------------------------------

if st.session_state.current_view == "landing":

    from frontend.views import landing
    landing.render()

elif st.session_state.current_view == "scorer":

    from frontend.views import scorer
    scorer.render()

elif st.session_state.current_view == "history":

    from frontend.views import history
    history.render()

elif st.session_state.current_view == "resources":

    from frontend.views import resources
    resources.render()
