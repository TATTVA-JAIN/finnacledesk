"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message (E followed by exactly 3 digits, case-insensitive)
    # Word boundaries ensure we don't match partial patterns like "EE012" or "E012A"
    found_ids = re.findall(r'\bE\d{3}\b', text, re.IGNORECASE)
    
    # Normalize to uppercase for comparison
    asker_id_upper = asker_id.upper()
    found_ids_upper = [id.upper() for id in found_ids]
    
    # Check if any found ID is different from the asker's
    for found_id in found_ids_upper:
        if found_id != asker_id_upper:
            return {
                "title": "Access not permitted",
                "reason": f"You can only view your own information. Questions about other employees' data are not allowed."
            }
    
    # No other employee IDs found, or only the asker's own ID
    return None
