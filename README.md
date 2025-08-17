# Streamlit Client for Google Agent Engine

This is a Streamlit web application that acts as a chat client for a conversational AI agent hosted on Google Cloud's Agent Engine (specifically, Dialogflow CX).

## Features

-   Interactive chat interface.
-   Maintains conversation history within a session.
-   Connects securely to your Dialogflow CX agent.
-   Easy to set up and run.

## Project Structure

```
.
├── .streamlit/
│   └── secrets.toml    # Your secrets and credentials (you need to create this)
├── app.py              # The main Streamlit application code
├── Makefile            # Commands for installation and running the app
├── README.md           # This file
└── requirements.txt    # Python dependencies
```

## Prerequisites

-   Python 3.8+
-   A Google Cloud Project with the Dialogflow API enabled.
-   A Dialogflow CX Agent already created.
-   A Google Cloud Service Account with the "Dialogflow API Client" role, and its JSON key file. Or, `gcloud` CLI installed and authenticated for local development.

## Setup and Installation

1.  **Create a project directory and the files above.**

2.  **Create a Python virtual environment (recommended):**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    Use the `Makefile` to install the required Python packages.
    ```bash
    make install
    ```

4.  **Configure your credentials:**
    You need to provide your Google Cloud project details and agent information to the application. This is done via a `secrets.toml` file.

    -   Create a directory named `.streamlit`:
        ```bash
        mkdir .streamlit
        ```
    -   Create a file named `secrets.toml` inside the `.streamlit` directory:
        ```bash
        touch .streamlit/secrets.toml
        ```
    -   Add your configuration to `.streamlit/secrets.toml`. It should look like this:

        ```toml
        # .streamlit/secrets.toml

        # Google Cloud Project details
        [gcp]
        project_id = "your-gcp-project-id"

        # Agent Engine (Dialogflow CX) details
        [agent]
        location_id = "your-agent-location"  # e.g., "us-central1"
        agent_id = "your-agent-id"          # The UUID of your agent
        ```

5.  **Set up Google Cloud Authentication:**

    There are two main ways to authenticate:

    *   **Local Development (Recommended):** Use the `gcloud` CLI. This is the easiest way to get started locally.
        ```bash
        # Install gcloud if you haven't already: https://cloud.google.com/sdk/docs/install
        gcloud auth application-default login
        ```
        The application will automatically pick up these credentials.

    *   **Service Account (for Deployment):** If you are deploying this app (e.g., to Streamlit Community Cloud), you should use a service account.
        -   Create a service account in your GCP project and grant it the `Dialogflow API Client` role.
        -   Download the JSON key file for the service account.
        -   Add the contents of the JSON key file to your `secrets.toml` under the `[gcp]` section. Streamlit can parse the full JSON key content.

        Example `secrets.toml` with a service account key:
        ```toml
        [gcp]
        project_id = "your-gcp-project-id"
        type = "service_account"
        private_key_id = "..."
        private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
        client_email = "..."
        # ... and so on for all fields from the JSON key file
        ```

## Running the Application

Once the dependencies are installed and secrets are configured, run the app using the `Makefile`:

```bash
make run
```

This will start the Streamlit server, and you can access the application in your web browser at `http://localhost:8501`.