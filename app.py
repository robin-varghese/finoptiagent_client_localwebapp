# app.py

import streamlit as st
import vertexai
import json
import logging

# --- THE CORRECT AND FINAL FIX ---
# This is the direct import from your original working notebook.
# It explicitly imports the submodule, making the `vertexai.agent_engines`
# path available for use.
import vertexai.agent_engines

# --- Logger Configuration ---
# Configure logging to provide insights into the application's execution.
# This is helpful for debugging in development and monitoring in production.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# --- Page Configuration ---
st.set_page_config(
    page_title="Agent Client",
    page_icon="🤖",
    layout="centered",
)

st.title("🤖 AI Agent Client")
st.caption("A Streamlit interface for your Google Cloud Agent Engine")


# --- Authentication & Initialization ---
# This block handles application setup, including checking for necessary secrets
# and initializing the connection to Google Cloud Vertex AI.
logger.info("Application starting up...")
try:
    # Verify that all required secrets are present in the .streamlit/secrets.toml file.
    required_secrets = ["project_id", "location", "agent_engine_id"]
    if not all(k in st.secrets for k in required_secrets):
        st.error("🚨 Missing secrets! Please add `project_id`, `location`, and `agent_engine_id` to your .streamlit/secrets.toml file.")
        logger.error("Missing one or more required secrets. Halting execution.")
        st.stop()
    logger.info("All required secrets are present.")

    # Initialize the Vertex AI SDK with the project and location from secrets.
    # This is a prerequisite for interacting with any Vertex AI services.
    vertexai.init(project=st.secrets["project_id"], location=st.secrets["location"])
    logger.info(f"Vertex AI initialized for project '{st.secrets['project_id']}' in '{st.secrets['location']}'.")

except Exception as e:
    # Catch any exception during initialization and display a helpful error message.
    logger.error(f"Vertex AI initialization failed: {e}", exc_info=True)
    st.error(f"""
        **Vertex AI Initialization Failed.**
        Please ensure you have authenticated with the Google Cloud CLI:
        Error: {e}
    """)
    st.stop()


# --- Agent Engine Connection (Cached) ---
@st.cache_resource
def get_agent_engine():
    """
    Initializes and returns the Agent Engine instance.

    Uses @st.cache_resource to ensure this expensive operation (connecting to the
    agent) is only performed once per session, improving performance.
    The resource is cached and reused on subsequent runs of the script.

    Returns:
        An initialized Vertex AI Agent Engine instance.
    """
    logger.info(f"Attempting to connect to Agent Engine: {st.secrets['agent_engine_id']}")
    try:
        # With the correct import, this call will now succeed.
        agent = vertexai.agent_engines.get(st.secrets["agent_engine_id"])
        logger.info("Successfully connected to the Agent Engine.")
        return agent
    except Exception as e:
        # If connection fails, log the detailed error and stop the app.
        logger.error(f"Failed to connect to the Agent Engine: {e}", exc_info=True)
        st.error(f"Failed to connect to the Agent Engine. Please check the ID and your permissions. Error: {e}")
        st.stop()

agent = get_agent_engine()


# --- Chat History Management ---
# `st.session_state` is used to persist data across user interactions.
# We initialize a 'messages' list to store the conversation history.
if "messages" not in st.session_state:
    st.session_state.messages = []
    logger.info("Initialized new chat history in session state.")

# Display chat messages from history on each rerun.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        # The content can be a simple string or a dictionary containing the
        # final answer and the thought process for assistant messages.
        if isinstance(message["content"], dict):
            # Display the final answer directly.
            st.write(message["content"]["Final Answer"])
            # Put the detailed thought process in an expandable section.
            with st.expander("Show thought process"):
                thought_steps = "\n\n".join(message["content"]["Thought Process"])
                st.markdown(thought_steps)
        else:
            # For user messages, content is just a string.
            st.markdown(message["content"])

# --- Chat Input and Streaming Logic ---
# This block captures user input and manages the conversation flow with the agent.
if prompt := st.chat_input("What can I help you with?"):
    logger.info(f"User entered a new prompt: '{prompt}'")
    # Add user's message to the chat history and display it.
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Process the prompt with the agent and display the response.
    with st.chat_message("assistant"):
        # Use placeholders for the response and thought process to update them in real-time.
        message_placeholder = st.empty()
        thinking_placeholder = st.empty()
        full_response = ""
        thought_process_steps = []

        try:
            logger.info("Sending prompt to agent for streaming query.")
            # Use the .stream_query() method to get a streaming response from the agent.
            stream = agent.stream_query(message=prompt, user_id="streamlit-user")

            # Iterate through the events in the stream from the agent.
            for event in stream:
                is_text_chunk = False
                
                # The event payload from the ADK agent is a dictionary.
                # We need to parse it to find the actual text chunks for the final answer.
                if isinstance(event.get("content"), dict):
                    content = event["content"]
                    if isinstance(content.get("parts"), list):
                        for part in content["parts"]:
                            if isinstance(part, dict) and "text" in part:
                                text_chunk = part["text"]
                                if text_chunk:
                                    full_response += text_chunk
                                    # Update the placeholder with the accumulating response.
                                    message_placeholder.markdown(full_response + "▌")
                                    is_text_chunk = True
                
                # Any event that is not a text chunk is considered part of the "thought process".
                # This provides visibility into the agent's reasoning steps.
                if not is_text_chunk:
                    step = f"**Agent Event:**\n```json\n{json.dumps(event, indent=2)}\n```"
                    thought_process_steps.append(step)

                # Update the thought process display if there are any steps.
                if thought_process_steps:
                    with thinking_placeholder.expander("Show thought process", expanded=False):
                        st.markdown("\n\n".join(thought_process_steps))
            
            # Display the final, complete response without the cursor.
            message_placeholder.markdown(full_response)
            logger.info("Successfully received and displayed streamed response from agent.")

        except Exception as e:
            # Handle any errors during the streaming query.
            logger.error(f"An error occurred while querying the agent: {e}", exc_info=True)
            st.error(f"An error occurred while querying the agent: {e}")
            full_response = "Sorry, an error occurred while processing your request."
            message_placeholder.markdown(full_response)

    # Store the complete assistant message, including the final answer and
    # the thought process, in the session state for history.
    assistant_message = {
        "Final Answer": full_response,
        "Thought Process": thought_process_steps
    }
    st.session_state.messages.append({"role": "assistant", "content": assistant_message})