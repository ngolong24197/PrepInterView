"""
Utility functions for AI modules
"""
import json
import re
from typing import Any, Optional


def extract_json_from_text(text: str) -> Optional[Any]:
    """
    Extract JSON from text that might contain extra content
    
    Args:
        text: Text that might contain JSON
        
    Returns:
        Parsed JSON object or None
    """
    # Try direct parse first
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        pass
    
    # Try to find JSON in text (look for {...} or [...])
    # Find JSON object
    json_obj_match = re.search(r'\{.*\}', text, re.DOTALL)
    if json_obj_match:
        try:
            return json.loads(json_obj_match.group())
        except json.JSONDecodeError:
            pass
    
    # Find JSON array
    json_arr_match = re.search(r'\[.*\]', text, re.DOTALL)
    if json_arr_match:
        try:
            return json.loads(json_arr_match.group())
        except json.JSONDecodeError:
            pass
    
    # Find JSON between code blocks
    code_block_match = re.search(r'```(?:json)?\s*(\{.*?\}|\[.*?\])\s*```', text, re.DOTALL)
    if code_block_match:
        try:
            return json.loads(code_block_match.group(1))
        except json.JSONDecodeError:
            pass
    
    return None
