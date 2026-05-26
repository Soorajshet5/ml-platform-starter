from groq import Groq
import os

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

tools = [
    {
        "type": "function",
        "function": {
            "name": "summarize_text",
            "description": "Summarizes a given text into a concise summary",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "The text to summarize"}
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluates a mathematical expression and returns the result",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "Math expression e.g. 2+2*10"}
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_sip",
            "description": "Calculates SIP (Systematic Investment Plan) corpus for monthly investments",
            "parameters": {
                "type": "object",
                "properties": {
                    "monthly_amount": {"type": "number", "description": "Monthly investment amount in INR"},
                    "annual_return": {"type": "number", "description": "Expected annual return percentage e.g. 12 for 12%"},
                    "months": {"type": "integer", "description": "Number of months to invest"}
                },
                "required": ["monthly_amount", "annual_return", "months"]
            }
        }
    }
]

def summarize_text(text: str) -> str:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "Summarize the following text concisely."},
            {"role": "user", "content": text}
        ]
    )
    return response.choices[0].message.content

def calculate(expression: str) -> str:
    try:
        expression = expression.replace("^", "**")
        result = eval(expression, {"__builtins__": {}})
        return str(result)
    except Exception as e:
        return f"Error: {str(e)}"

def calculate_sip(monthly_amount: float, annual_return: float, months: int) -> str:
    try:
        monthly_rate = annual_return / 100 / 12
        corpus = 0
        for _ in range(months):
            corpus = (corpus + monthly_amount) * (1 + monthly_rate)
        invested = monthly_amount * months
        gains = corpus - invested
        return f"Total corpus: ₹{round(corpus, 2)} | Invested: ₹{invested} | Gains: ₹{round(gains, 2)}"
    except Exception as e:
        return f"Error: {str(e)}"
