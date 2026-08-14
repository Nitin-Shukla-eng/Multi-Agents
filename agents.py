from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import make_web_search_tool, scrape_url
from dotenv import load_dotenv
import os

load_dotenv()


def get_llm(openai_api_key: str = None):
    """
    Builds the shared chat model. If no key is passed, falls back to
    OPENAI_API_KEY from the environment/.env (local CLI usage unchanged).
    """
    api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
    return ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=api_key)


# 1st agent
def build_search_agent(openai_api_key: str = None, tavily_api_key: str = None):
    llm = get_llm(openai_api_key)
    web_search = make_web_search_tool(tavily_api_key)
    return create_agent(
        model=llm,
        tools=[web_search]
    )


# 2nd agent
def build_reader_agent(openai_api_key: str = None):
    llm = get_llm(openai_api_key)
    return create_agent(
        model=llm,
        tools=[scrape_url]
    )


# writer chain

writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),
    ("human", """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list all URLs found in the research)

Be detailed, factual and professional."""),
])


def build_writer_chain(openai_api_key: str = None):
    llm = get_llm(openai_api_key)
    return writer_prompt | llm | StrOutputParser()


# critic chain

critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""),
])


def build_critic_chain(openai_api_key: str = None):
    llm = get_llm(openai_api_key)
    return critic_prompt | llm | StrOutputParser()
