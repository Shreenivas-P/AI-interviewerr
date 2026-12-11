import os
from typing import Optional, Tuple

import requests
from dotenv import load_dotenv
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


load_dotenv()

BEY_API_BASE = "https://api.bey.dev"
BEY_MANAGED_AGENT_BASE = "https://bey.chat"


def _setting(name: str, default: str = "") -> str:
    value = os.getenv(name)
    if value:
        return value
    try:
        return str(st.secrets.get(name, default))
    except StreamlitSecretNotFoundError:
        return default


def get_avatar_status() -> Tuple[bool, Optional[str]]:
    agent_id = _setting("BEY_AGENT_ID").strip()
    api_key = _setting("BEY_API_KEY").strip()
    if not agent_id:
        return False, "Beyond Presence is not configured. Set BEY_AGENT_ID to enable the optional avatar."
    if not api_key:
        return True, "Managed-agent mode is available; BEY_API_KEY is optional for iframe embedding."
    try:
        response = requests.get(
            f"{BEY_API_BASE}/v1/auth/verify",
            headers={"x-api-key": api_key},
            timeout=10,
        )
        if response.status_code == 204:
            return True, "Beyond Presence is connected."
        if response.status_code == 401:
            return False, "Beyond Presence API key is invalid."
        return True, f"Avatar embedding is available (API verification returned HTTP {response.status_code})."
    except requests.RequestException:
        return True, "Avatar embedding is available; API verification could not be reached."


def get_managed_agent_url() -> Optional[str]:
    agent_id = _setting("BEY_AGENT_ID").strip()
    if not agent_id:
        return None
    return f"{BEY_MANAGED_AGENT_BASE}/agent/{agent_id}"
