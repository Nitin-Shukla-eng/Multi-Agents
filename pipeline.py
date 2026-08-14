from agents import build_reader_agent, build_search_agent, build_writer_chain, build_critic_chain


def run_research_pipeline(topic: str, openai_api_key: str = None, tavily_api_key: str = None) -> dict:
    """
    Runs the full pipeline. Pass openai_api_key / tavily_api_key to use
    specific keys (e.g. a visitor's own keys in a deployed app). If left
    as None, falls back to OPENAI_API_KEY / TAVILY_API_KEY from .env,
    same as before.
    """

    state = {}

    # search agent working
    print("\n" + " ="*50)
    print("step 1 - search agent is working ...")
    print("="*50)

    search_agent = build_search_agent(openai_api_key=openai_api_key, tavily_api_key=tavily_api_key)
    search_result = search_agent.invoke({
        "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
    })
    state["search_results"] = search_result['messages'][-1].content

    print("\n search result ", state['search_results'])

    # step 2 - reader agent
    print("\n" + " ="*50)
    print("step 2 - Reader agent is scraping top resources ...")
    print("="*50)

    reader_agent = build_reader_agent(openai_api_key=openai_api_key)
    reader_result = reader_agent.invoke({
        "messages": [("user",
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results:\n{state['search_results'][:800]}"
        )]
    })

    state['scraped_content'] = reader_result['messages'][-1].content

    print("\nscraped content: \n", state['scraped_content'])

    # step 3 - writer chain

    print("\n" + " ="*50)
    print("step 3 - Writer is drafting the report ...")
    print("="*50)

    research_combined = (
        f"SEARCH RESULTS : \n {state['search_results']} \n\n"
        f"DETAILED SCRAPED CONTENT : \n {state['scraped_content']}"
    )

    writer_chain = build_writer_chain(openai_api_key=openai_api_key)
    state["report"] = writer_chain.invoke({
        "topic": topic,
        "research": research_combined
    })

    print("\n Final Report\n", state['report'])

    # critic report

    print("\n" + " ="*50)
    print("step 4 - critic is reviewing the report ")
    print("="*50)

    critic_chain = build_critic_chain(openai_api_key=openai_api_key)
    state["feedback"] = critic_chain.invoke({
        "report": state['report']
    })

    print("\n critic report \n", state['feedback'])

    return state


if __name__ == "__main__":
    topic = input("\n Enter a research topic : ")
    run_research_pipeline(topic)
