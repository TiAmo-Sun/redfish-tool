from jsonpath_ng import parse
from typing import Any, List

def extract_values(data: Any, jsonpath: str) -> List[Any]:
    try:
        if not jsonpath.startswith("$"):
            jsonpath = "$." + jsonpath
        
        jsonpath_expr = parse(jsonpath)
        matches = jsonpath_expr.find(data)
        return [match.value for match in matches]
    except Exception:
        return []

def build_jsonpath(path_parts: List[str]) -> str:
    return "$." + ".".join(path_parts)
