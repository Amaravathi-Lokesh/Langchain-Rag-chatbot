import os
import base64
import hashlib
import secrets
import urllib.parse

import requests
import streamlit as st

from dotenv import load_dotenv
from supabase import create_client
load_dotenv()

SUPABASE_URL = os.getenv("supabase_url")
SUPABASE_KEY = os.getenv("supabase_key")

API_URL = "http://127.0.0.1:8000"
REDIRECT_URL = "http://localhost:8501"

if not SUPABASE_URL:
    st.error("SUPABASE_URL is missing from .env")
    st.stop()

if not SUPABASE_KEY:
    st.error("SUPABASE_KEY is missing from .env")
    st.stop()

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)


# ============================================================
# PKCE helpers
# ============================================================

def generate_code_verifier() -> str:
    return secrets.token_urlsafe(64)


def generate_code_challenge(
    verifier: str
) -> str:

    digest = hashlib.sha256(
        verifier.encode("ascii")
    ).digest()

    return (
        base64.urlsafe_b64encode(digest)
        .rstrip(b"=")
        .decode("ascii")
    )


# ============================================================
# Process-wide verifier store
# ============================================================

@st.cache_resource
def get_verifier_store():
    return {}


verifier_store = get_verifier_store()


# ============================================================
# OAuth callback
# ============================================================

auth_code = st.query_params.get("code")
ref_token = st.query_params.get("ref")


if auth_code:

    if not ref_token:

        st.error(
            "OAuth reference is missing. "
            "Please start login again."
        )

        st.query_params.clear()
        st.stop()

    verifier = verifier_store.pop(
        ref_token,
        None
    )

    if not verifier:

        st.error(
            "Login session expired or invalid. "
            "Please start again."
        )

        st.query_params.clear()
        st.stop()

    try:

        response = (
            supabase.auth.exchange_code_for_session(
                {
                    "auth_code": auth_code,
                    "code_verifier": verifier,
                }
            )
        )

        session = response.session

        if session is None:

            st.error(
                "No authentication session returned."
            )

            st.query_params.clear()
            st.stop()

        st.session_state.access_token = (
            session.access_token
        )

        st.session_state.refresh_token = (
            session.refresh_token
        )

        st.session_state.user = (
            session.user
        )

        st.query_params.clear()

        st.rerun()

    except Exception as exc:

        st.error(
            f"Authentication failed: {exc}"
        )

        st.query_params.clear()
        st.stop()

# ============================================================
# Login
# ============================================================

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "refresh_token" not in st.session_state:
    st.session_state.refresh_token = None

if "user" not in st.session_state:
    st.session_state.user = None


if not st.session_state.access_token:

    st.title("🤖 RAG Chatbot")

    st.write(
        "Sign in with Google to continue."
    )

    # Create PKCE verifier
    verifier = generate_code_verifier()

    # Create challenge
    challenge = generate_code_challenge(
        verifier
    )

    # Create a short random reference.
    # We do NOT put the verifier itself into
    # the URL.
    ref_token = secrets.token_urlsafe(16)

    verifier_store[ref_token] = verifier

    params = {
        "provider": "google",

        # Supabase will return to our app
        # with ?ref=<ref_token>&code=<auth_code>
        "redirect_to": (
            f"{REDIRECT_URL}?ref={ref_token}"
        ),

        "code_challenge": challenge,
        "code_challenge_method": "S256",

        # IMPORTANT:
        # no custom state
    }

    oauth_url = (
        f"{SUPABASE_URL}/auth/v1/authorize?"
        + urllib.parse.urlencode(params)
    )

    st.link_button(
        "Continue with Google",
        oauth_url
    )

    st.stop()
# ============================================================
# Session state initialization
# ============================================================

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "refresh_token" not in st.session_state:
    st.session_state.refresh_token = None

if "user" not in st.session_state:
    st.session_state.user = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "uploaded_file" not in st.session_state:
    st.session_state.uploaded_file = None
# ============================================================
# Logged-in user
# ============================================================

user = st.session_state.user


st.sidebar.success(
    f"Signed in as {user.email}"
)


# ============================================================
# Logout
# ============================================================

if st.sidebar.button("Logout"):

    try:

        supabase.auth.sign_out()

    except Exception:
        pass

    finally:

        st.session_state.clear()
        st.rerun()


# ============================================================
# Authorization headers
# ============================================================

headers = {
    "Authorization": (
        f"Bearer "
        f"{st.session_state.access_token}"
    )
}


# ============================================================
# Title
# ============================================================

st.title("🤖 RAG Chatbot")


# ============================================================
# Document upload
# ============================================================

st.header("Upload Document")

uploaded_file = st.file_uploader(
    "Choose a document",
    type=[
        "pdf",
        "docx",
        "pptx",
        "txt",
        "md",
        "html",
        "htm",
    ],
)


if uploaded_file is not None:

    if st.button("Upload"):

        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                uploaded_file.type,
            )
        }

        try:

            response = requests.post(
                f"{API_URL}/documents/upload",
                headers=headers,
                files=files,
                timeout=300,
            )

            if response.status_code == 200:

                data = response.json()

                st.session_state.uploaded_file = (
                    uploaded_file.name
                )

                st.success(
                    f"{uploaded_file.name} "
                    "uploaded successfully."
                )

                st.json(data)

            elif response.status_code == 401:

                st.error(
                    "Your login session has expired. "
                    "Please log in again."
                )

                st.session_state.clear()
                st.rerun()

            else:

                st.error(
                    f"Upload failed: "
                    f"{response.text}"
                )

        except requests.RequestException as exc:

            st.error(
                f"Backend connection error: {exc}"
            )


# ============================================================
# Current uploaded file
# ============================================================

if st.session_state.uploaded_file:

    st.info(
        f"Current document: "
        f"{st.session_state.uploaded_file}"
    )


# ============================================================
# Chat
# ============================================================

st.header("Chat")


# Display existing messages
for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )


query = st.chat_input(
    "Ask a question about your documents..."
)


if query:

    # --------------------------------------------------------
    # Display user question immediately
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": query,
        }
    )

    with st.chat_message("user"):

        st.markdown(query)


    # --------------------------------------------------------
    # Call backend
    # --------------------------------------------------------

    try:

        response = requests.post(
            f"{API_URL}/chat",
            headers=headers,
            json={
                "query": query,
                "top_k": 5,
            },
            timeout=300,
        )


        if response.status_code == 200:

            data = response.json()

            answer = data.get(
                "answer",
                ""
            )


            # ------------------------------------------------
            # Assistant answer
            # ------------------------------------------------

            with st.chat_message(
                "assistant"
            ):

                st.markdown(answer)


                # ------------------------------------------------
                # Sources
                # ------------------------------------------------

                sources = data.get(
                    "sources",
                    []
                )

                if sources:

                    st.caption(
                        "Sources"
                    )

                    for source in sources:

                        filename = source.get(
                            "file",
                            "unknown"
                        )

                        page = source.get(
                            "page",
                            "N/A"
                        )

                        score = source.get(
                            "score"
                        )

                        if score is not None:

                            st.write(
                                f"📄 {filename} "
                                f"— Page {page} "
                                f"(score: {score:.3f})"
                            )

                        else:

                            st.write(
                                f"📄 {filename} "
                                f"— Page {page}"
                            )


            # ------------------------------------------------
            # Save assistant message in UI state
            # ------------------------------------------------

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer,
                }
            )


        elif response.status_code == 401:

            st.error(
                "Your login session has expired. "
                "Please log in again."
            )

            st.session_state.clear()
            st.rerun()


        else:

            st.error(
                f"Chat failed: "
                f"{response.text}"
            )


    except requests.RequestException as exc:

        st.error(
            f"Backend connection error: {exc}"
        )