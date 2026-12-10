"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Pattern: E or e, followed by 3 or 4 digits, as a whole word
    pattern = r"\b[Ee]\d{3,4}\b"
    found_ids = re.findall(pattern, text)
    
    # Compare each found ID with the asker's ID (case-insensitive)
    asker_id_upper = asker_id.upper()
    for found_id in found_ids:
        if found_id.upper() != asker_id_upper:
            return {
                "title": "Access Denied",
                "reason": f"You can only view your own information. Questions about other employees' data are not permitted."
            }
    
    return None
