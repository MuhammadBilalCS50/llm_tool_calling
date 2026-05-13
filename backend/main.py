import os
from typing import List

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI

from backend.schemas import ChatRequest, ChatResponse, ToolCallInfo
from backend.tools import TOOLS, TOOLS_BY_NAME

load_dotenv()

app = FastAPI(title="LLM Local Tools Demo", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_llm() -> ChatOpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="OPENAI_API_KEY is missing. Add it to your .env file or shell environment.",
        )

    return ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0,
        api_key=api_key,
    )


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "LLM Local Tools backend is running"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """
    1. Send the user message to the LLM with local Python tools bound.
    2. If the LLM chooses a tool, execute the local function.
    3. Send tool results back to the LLM for the final natural-language answer.
    """
    llm = get_llm()
    llm_with_tools = llm.bind_tools(TOOLS)

    messages = [
        SystemMessage(
            content=(
                "You are a helpful assistant. For arithmetic requests, use the bound "
                "local Python tools. Do not calculate manually when a suitable tool exists."
            )
        ),
        HumanMessage(content=request.message),
    ]

    first_response = llm_with_tools.invoke(messages)
    messages.append(first_response)

    executed_tools: List[ToolCallInfo] = []

    for tool_call in first_response.tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call.get("args", {})
        tool_id = tool_call.get("id")

        selected_tool = TOOLS_BY_NAME.get(tool_name)
        if selected_tool is None:
            raise HTTPException(status_code=400, detail=f"Unknown tool requested: {tool_name}")

        try:
            result = selected_tool.invoke(tool_args)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Tool execution failed: {exc}") from exc

        executed_tools.append(ToolCallInfo(name=tool_name, args=tool_args, result=result))
        messages.append(ToolMessage(content=str(result), tool_call_id=tool_id))

    # Final answer generation. If no tool was needed, first_response already has content,
    # but this second call keeps the response style consistent.
    final_response = llm.invoke(messages)

    return ChatResponse(answer=final_response.content, tool_calls=executed_tools)
