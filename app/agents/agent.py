from groq import Groq
import os, json
from app.agents.tools import tools, summarize_text, calculate, calculate_sip

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

TOOL_MAP = {
    "summarize_text": summarize_text,
    "calculate": calculate,
    "calculate_sip": calculate_sip
}

def run_agent(user_message: str) -> dict:
    messages = [
        {"role": "system", "content": "You are a helpful ML platform assistant. Use tools when appropriate."},
        {"role": "user", "content": user_message}
    ]
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )
        message = response.choices[0].message
        if message.tool_calls:
            tool_results = []
            for tool_call in message.tool_calls:
                fn_name = tool_call.function.name
                fn_args = json.loads(tool_call.function.arguments)
                result = TOOL_MAP[fn_name](**fn_args)
                tool_results.append({"tool": fn_name, "result": result})
            messages.append(message)
            for i, tool_call in enumerate(message.tool_calls):
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_results[i]["result"]
                })
            final = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages
            )
            return {"response": final.choices[0].message.content or "", "tools_used": tool_results}
        return {"response": message.content or "No response generated.", "tools_used": []}
    except Exception:
        fallback = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages
        )
        return {"response": fallback.choices[0].message.content or "No response generated.", "tools_used": []}
