# LLM Local Python Tools with OpenAI + LangChain

This project demonstrates how an LLM can call local Python functions as tools.

Example flow:

1. User asks: `Multiply 6 and 7`
2. The LLM selects `multiply_numbers`
3. The backend extracts arguments `{ "a": 6, "b": 7 }`
4. Python executes the local function
5. The result is sent back to the LLM
6. The LLM generates the final answer

## Project Structure

```text
llm-local-tools/
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── schemas.py
│   └── tools.py
├── frontend/
│   ├── index.html
│   ├── package.json
│   └── src/
│       ├── main.jsx
│       └── styles.css
├── .env.example
├── requirements.txt
└── README.md
```

## Backend Setup

At project root:

```bash
pip install -r requirements.txt
```

Create a `.env` file at the project root:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

Run backend from project root:

```bash
uvicorn backend.main:app --reload
```

Backend will run at:

```text
http://127.0.0.1:8000
```

## Frontend Setup

At project root/frontend:

```bash
npm install
npm run dev
```

Frontend will usually run at:

```text
http://localhost:5173
```

## Test Prompts

Try these in the frontend:

```text
Multiply 6 and 7
Add 15 and 27
Subtract 19 from 50
What is 8 times 9?
```

## Main Backend Logic

The local functions are defined in `backend/tools.py`:

```python
@tool
def add_numbers(a: float, b: float) -> float:
    """Add two numbers and return the result."""
    return a + b
```

The tools are bound to the OpenAI chat model in `backend/main.py`:

```python
llm_with_tools = llm.bind_tools(TOOLS)
```

When the LLM requests a tool call, the backend executes the matching local Python function and sends the result back to the model for final answer generation.

## API Endpoint

### POST `/chat`

Request:

```json
{
  "message": "Multiply 6 and 7"
}
```

Response:

```json
{
  "answer": "6 multiplied by 7 is 42.",
  "tool_calls": [
    {
      "name": "multiply_numbers",
      "args": {
        "a": 6,
        "b": 7
      },
      "result": 42
    }
  ],
  "error": null
}
```

## Notes

- Requires Python 3.10+.
- Requires Node.js 18+.
- Do not commit your `.env` file or API key.
- The backend uses FastAPI, LangChain, and `langchain-openai`.
- The frontend uses React + Vite.
