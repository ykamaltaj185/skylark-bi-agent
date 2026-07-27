import streamlit as st

from agent.agent import ask_agent


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Skylark Business Intelligence Agent",
    page_icon="📊",
    layout="wide"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }

    .subtitle {
        font-size: 1rem;
        color: #666666;
        margin-bottom: 2rem;
    }

    .metric-card {
        padding: 1rem;
        border-radius: 10px;
        border: 1px solid #dddddd;
        background-color: #fafafa;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="main-title">📊 Skylark Business Intelligence Agent</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Ask founder-level business questions using live data from Monday.com.'
    '</div>',
    unsafe_allow_html=True
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header("About the Agent")

    st.write(
        """
        This AI-powered Business Intelligence Agent connects to
        Monday.com and analyzes:

        - Sales Deals
        - Sales Pipeline
        - Work Orders
        - Billing
        - Collections
        - Receivables
        - Project Execution
        - Sector Performance
        """
    )

    st.divider()

    st.subheader("Example Questions")

    st.markdown(
        """
        **Pipeline**
        
        • How is our Mining pipeline looking?

        • How is our Energy pipeline looking this quarter?

        • What are our biggest active opportunities?

        **Finance**

        • How much have we billed and collected?

        • What are our outstanding receivables?

        **Operations**

        • How is project execution looking?

        • How many work orders are completed?

        **Leadership**

        • Give me a leadership update.

        • Give me an overall business update.
        """
    )

    st.divider()

    st.caption(
        "Data source: Monday.com"
    )

    st.caption(
        "Read-only integration"
    )


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:

    st.session_state.messages = []


# ============================================================
# DISPLAY PREVIOUS CHAT
# ============================================================

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )


# ============================================================
# USER INPUT
# ============================================================

user_question = st.chat_input(
    "Ask a business question..."
)


# ============================================================
# PROCESS QUESTION
# ============================================================

if user_question:

    # --------------------------------------------------------
    # DISPLAY USER MESSAGE
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_question
        }
    )

    with st.chat_message(
        "user"
    ):

        st.markdown(
            user_question
        )


    # --------------------------------------------------------
    # GENERATE AGENT RESPONSE
    # --------------------------------------------------------

    with st.chat_message(
        "assistant"
    ):

        with st.spinner(
            "Fetching latest data from Monday.com..."
        ):

            try:

                answer = ask_agent(
                    user_question
                )

            except Exception as e:

                answer = (
                    "I encountered an error while "
                    "processing your request.\n\n"
                    f"**Error:** `{str(e)}`\n\n"
                    "Please try again or rephrase your question."
                )


        st.markdown(
            answer
        )


    # --------------------------------------------------------
    # SAVE ASSISTANT RESPONSE
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Skylark Business Intelligence Agent • "
    "Live Monday.com Data • Read-only"
)