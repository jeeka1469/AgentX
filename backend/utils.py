import json
import re

def parse_json_from_llm(content: str) -> dict | list:
    match = re.search(r"```(?:json)?(.*?)```", content, re.DOTALL)
    if match:
        json_str = match.group(1).strip()
    else:
        json_str = content.strip()
    
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        return {}

def format_findings(findings: list[dict]) -> str:
    if not findings:
        return "No findings yet."
    
    formatted = []
    for f in findings:
        task = f.get("subtask", "Unknown Task")
        result = f.get("result", {})
        data = result.get("data", [])
        
        data_str = str(data)
        if len(data_str) > 1000:
            data_str = data_str[:1000] + "... [truncated]"
        formatted.append(f"Subtask: {task}\nResult:\n{data_str}\n")
    return "\n".join(formatted)
