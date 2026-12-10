import os

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

from prompts import SYSTEM_PROMPT_V0, SYSTEM_PROMPT_V1, SYSTEM_PROMPT_V2


# Change to "V1" to test the shorter Devil's Advocate prompt.
DEVILS_ADVOCATE_VERSION = "V2"

PROMPTS = {
    "V0": SYSTEM_PROMPT_V0,
    "V1": SYSTEM_PROMPT_V1,
    "V2": SYSTEM_PROMPT_V2,
}

load_dotenv()

st.set_page_config(page_title="Devil's Advocate", layout="centered")

st.title("Devil's Advocate")
st.caption("Challenge your assumptions. Sharpen your argument.")
st.divider()

mode = st.sidebar.radio(
    "Conversation mode",
    ("Devil's Advocate", "General AI"),
    key="chat_mode",
)
version = "V0" if mode == "General AI" else DEVILS_ADVOCATE_VERSION
instructions = PROMPTS[version]
chat_context = (mode, version)

new_chat = st.sidebar.button("New Chat")
if new_chat or st.session_state.get("chat_context") != chat_context:
    st.session_state.messages = []
    st.session_state.chat_context = chat_context

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

placeholder = (
    "State a claim you'd like to debate..."
    if mode == "Devil's Advocate"
    else "Ask a question or enter a message..."
)
# The chat input returns a value only on the run that handles its submission.
prompt = st.chat_input(placeholder)

if prompt and prompt.strip():
    user_message = {"role": "user", "content": prompt}
    pending_messages = st.session_state.messages + [user_message]

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                client = OpenAI(max_retries=0)
                response = client.responses.create(
                    model=os.environ["OPENAI_MODEL"],
                    instructions=instructions,
                    input=pending_messages,
                    reasoning={"effort": "none"},
                    max_output_tokens=500,
                    store=False,
                )

                answer = response.output_text
                if response.status != "completed" or not answer.strip():
                    raise RuntimeError("Incomplete or empty response.")

        except Exception:
            st.error("Failed to get a response. Please try again.")

        else:
            assistant_message = {"role": "assistant", "content": answer}
            st.session_state.messages = pending_messages + [assistant_message]
            st.markdown(answer)
