"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message (E or e, followed by 3 or 4 digits)
    staff_id_pattern = r'[Ee]\d{3,4}'
    found_ids = re.findall(staff_id_pattern, text)
    
    if not found_ids:
        return None
    
    # Normalize to uppercase for comparison
    asker_id_upper = asker_id.upper()
    found_ids_upper = [id.upper() for id in found_ids]
    
    # Check if any found ID is different from the asker's
    other_ids = [id for id in found_ids_upper if id != asker_id_upper]
    
    if other_ids:
        return {
            "title": "Access denied",
            "reason": "You can only ask about your own expense claims and data. Questions about other employees' information are not permitted."
        }
    
    return None
