
import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from prompts import SYSTEM_PROMPT_V2

load_dotenv()

st.title("My Chatbot")

# 1. Initialize conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# 2. Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 3. Accept new user input
prompt = st.chat_input("Enter your message")

if prompt and prompt.strip():

    user_message = {
        "role": "user",
        "content": prompt,
    }

    # Create temporary history without modifying saved history
    pending_messages = st.session_state.messages + [user_message]

    # 4. Display new user message
    with st.chat_message("user"):
        st.markdown(prompt)

    # 5. Generate assistant response
    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                client = OpenAI(max_retries=0)

                response = client.responses.create(
                    model=os.environ["OPENAI_MODEL"],
                    instructions=SYSTEM_PROMPT_V2,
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
            assistant_message = {
                "role": "assistant",
                "content": answer,
            }

            # 6. Save both messages only after API success
            st.session_state.messages = pending_messages + [
                assistant_message
            ]

            st.markdown(answer)
