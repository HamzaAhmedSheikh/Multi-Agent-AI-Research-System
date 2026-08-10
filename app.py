import streamlit as st

from agents import build_reader_agent, build_search_agent, critic_chain, writer_chain

st.set_page_config(
    page_title="Multi-agent research system",
    page_icon=":material/lab_research:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# Pipeline logic (same steps as pipeline.py), broken into functions so the UI
# can update after each step instead of waiting for the whole thing to finish.
# ----------------------------------------------------------------------------


def run_search_step(topic: str) -> str:
    search_agent = build_search_agent()
    result = search_agent.invoke(
        {
            "messages": [
                (
                    "user",
                    f"Find recent, reliable and detailed information about: {topic}",
                )
            ]
        }
    )
    return result["messages"][-1].content


def run_reader_step(topic: str, search_results: str) -> str:
    reader_agent = build_reader_agent()
    result = reader_agent.invoke(
        {
            "messages": [
                (
                    "user",
                    f"Based on the following search results about '{topic}', "
                    f"pick the most relevant URL and scrape it for deeper content.\n\n"
                    f"Search Results:\n{search_results[:800]}",
                )
            ]
        }
    )
    return result["messages"][-1].content


def run_writer_step(topic: str, search_results: str, scraped_content: str) -> str:
    research_combined = (
        f"SEARCH RESULTS : \n {search_results} \n\n"
        f"DETAILED SCRAPED CONTENT : \n {scraped_content}"
    )
    return writer_chain.invoke(
        {
            "topic": topic,
            "research": research_combined,
        }
    )


def run_critic_step(report: str) -> str:
    return critic_chain.invoke({"report": report})


# ----------------------------------------------------------------------------
# Presentation metadata — describes the four stages for the UI only.
# ----------------------------------------------------------------------------

STAGES = [
    {
        "key": "search_results",
        "name": "Search agent",
        "icon": ":material/travel_explore:",
        "blurb": "Finds recent, reliable sources",
        "running": "Searching the web for sources",
        "done": "Sources gathered",
        "detail": "Querying the web for recent, reliable information on the topic.",
    },
    {
        "key": "scraped_content",
        "name": "Reader agent",
        "icon": ":material/menu_book:",
        "blurb": "Scrapes the best source for detail",
        "running": "Reading the most relevant page",
        "done": "Page content extracted",
        "detail": "Picking the most relevant URL from the results and scraping it.",
    },
    {
        "key": "report",
        "name": "Writer",
        "icon": ":material/edit_note:",
        "blurb": "Drafts a structured report",
        "running": "Drafting the report",
        "done": "Report drafted",
        "detail": "Combining the search and scraped content into a structured report.",
    },
    {
        "key": "feedback",
        "name": "Critic",
        "icon": ":material/rate_review:",
        "blurb": "Reviews and scores the report",
        "running": "Reviewing the report",
        "done": "Review complete",
        "detail": "Scoring the report and listing strengths and areas to improve.",
    },
]

EMPTY_STATE = {stage["key"]: None for stage in STAGES}

# ----------------------------------------------------------------------------
# Session state setup
# ----------------------------------------------------------------------------

if "state" not in st.session_state:
    st.session_state.state = dict(EMPTY_STATE)
if "running" not in st.session_state:
    st.session_state.running = False
if "topic" not in st.session_state:
    st.session_state.topic = ""

# ----------------------------------------------------------------------------
# Sidebar — app info and the pipeline outline
# ----------------------------------------------------------------------------

with st.sidebar:
    st.subheader("How it works", anchor=False)
    st.caption("Four agents hand their output down the chain.")

    # Compact boxes: stage name with its description underneath, both sized
    # small so all four plus the button still fit without scrolling.
    with st.container(gap="small"):
        for position, stage in enumerate(STAGES, start=1):
            done = bool(st.session_state.state[stage["key"]])
            icon = ":material/check_circle:" if done else stage["icon"]
            with st.container(border=True):
                st.markdown(
                    f"{icon} :small[**{position} · {stage['name']}**]  \n"
                    f":small[:gray[{stage['blurb']}]]"
                )

    if st.button(
        "Clear results",
        icon=":material/delete_sweep:",
        width="stretch",
        disabled=st.session_state.running,
    ):
        st.session_state.state = dict(EMPTY_STATE)
        st.session_state.topic = ""
        st.rerun()

# ----------------------------------------------------------------------------
# Header and topic input
# ----------------------------------------------------------------------------

st.title("Multi-agent research system")
st.caption("Search, read, write, critique — an agent pipeline that researches for you.")

with st.form("research", border=True):
    topic = st.text_input(
        "Research topic",
        placeholder="e.g. Advances in solid-state batteries",
        help="Anything you want a sourced, structured report on.",
    )
    with st.container(horizontal=True, horizontal_alignment="right"):
        submitted = st.form_submit_button(
            "Run pipeline",
            type="primary",
            icon=":material/play_arrow:",
            disabled=st.session_state.running,
        )

# ----------------------------------------------------------------------------
# Pipeline run — identical order and calls as before, wrapped in status blocks
# ----------------------------------------------------------------------------

if submitted and topic.strip():
    st.session_state.running = True
    st.session_state.topic = topic.strip()
    st.session_state.state = dict(EMPTY_STATE)

    try:
        # Step 1 - Search
        with st.status(
            f"Step 1/4 — {STAGES[0]['running']}...", expanded=True
        ) as status:
            st.caption(STAGES[0]["detail"])
            st.session_state.state["search_results"] = run_search_step(topic)
            status.update(
                label=f"Step 1/4 — {STAGES[0]['done']}",
                state="complete",
                expanded=False,
            )

        # Step 2 - Reader
        with st.status(
            f"Step 2/4 — {STAGES[1]['running']}...", expanded=True
        ) as status:
            st.caption(STAGES[1]["detail"])
            st.session_state.state["scraped_content"] = run_reader_step(
                topic, st.session_state.state["search_results"]
            )
            status.update(
                label=f"Step 2/4 — {STAGES[1]['done']}",
                state="complete",
                expanded=False,
            )

        # Step 3 - Writer
        with st.status(
            f"Step 3/4 — {STAGES[2]['running']}...", expanded=True
        ) as status:
            st.caption(STAGES[2]["detail"])
            st.session_state.state["report"] = run_writer_step(
                topic,
                st.session_state.state["search_results"],
                st.session_state.state["scraped_content"],
            )
            status.update(
                label=f"Step 3/4 — {STAGES[2]['done']}",
                state="complete",
                expanded=False,
            )

        # Step 4 - Critic
        with st.status(
            f"Step 4/4 — {STAGES[3]['running']}...", expanded=True
        ) as status:
            st.caption(STAGES[3]["detail"])
            st.session_state.state["feedback"] = run_critic_step(
                st.session_state.state["report"]
            )
            status.update(
                label=f"Step 4/4 — {STAGES[3]['done']}",
                state="complete",
                expanded=False,
            )

        st.toast("Pipeline finished", icon=":material/check_circle:")

    except Exception as e:
        st.error(f"Pipeline failed: {e}", icon=":material/error:")
    finally:
        st.session_state.running = False

elif submitted:
    st.warning("Enter a research topic first.", icon=":material/info:")

# ----------------------------------------------------------------------------
# Results display
# ----------------------------------------------------------------------------

state = st.session_state.state

if any(state.values()):
    if st.session_state.topic:
        st.subheader(st.session_state.topic, anchor=False)

    tab_report, tab_feedback, tab_search, tab_scraped = st.tabs(
        ["Report", "Critic feedback", "Search results", "Scraped content"]
    )

    with tab_report:
        if state["report"]:
            with st.container(horizontal=True, horizontal_alignment="right"):
                st.download_button(
                    "Download report",
                    data=state["report"],
                    file_name="research_report.md",
                    mime="text/markdown",
                    icon=":material/download:",
                )
            st.markdown(state["report"])
        else:
            st.caption("Report not generated yet.")

    with tab_feedback:
        if state["feedback"]:
            st.markdown(state["feedback"])
        else:
            st.caption("No feedback yet.")

    with tab_search:
        if state["search_results"]:
            st.caption("Raw output from the search agent.")
            st.code(state["search_results"], language=None, wrap_lines=True, height=420)
        else:
            st.caption("No search results yet.")

    with tab_scraped:
        if state["scraped_content"]:
            st.caption("Raw output from the reader agent.")
            st.code(state["scraped_content"], language=None, wrap_lines=True, height=420)
        else:
            st.caption("No scraped content yet.")

elif not st.session_state.running:
    with st.container(border=True, horizontal_alignment="center"):
        st.space("small")
        st.markdown(":material/science:", text_alignment="center")
        st.markdown("**No research yet**", text_alignment="center")
        st.caption(
            "Enter a topic above and run the pipeline to get a sourced report.",
            text_alignment="center",
        )
        st.space("small")
