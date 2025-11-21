import json
from typing import Dict, Any, List

def get_claim(claim_id: str) -> Dict[str, Any]:
    """
    Retrieve a single synthetic claim by its ID.

    This function reads from the local JSONL file `data/claims.jsonl`,
    finds the claim with the matching `claim_id`, and returns it as
    a Python dictionary. If no claim is found, it returns an empty dict.

    Args:
        claim_id: The unique ID of the claim to retrieve (e.g., "C001").

    Returns:
        A dictionary representing the claim, with fields such as:
        - claim_id
        - patient_id
        - patient_age
        - patient_gender
        - plan_id
        - provider_npi
        - place_of_service
        - diagnosis_codes
        - procedure_codes
        - hcpcs_codes
        - total_charges
    """
    file_path = "data/claims.jsonl"

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue  # skip empty lines

                record = json.loads(line)

                if record.get("claim_id") == claim_id:
                    return record

    except FileNotFoundError:
        # If the file doesn't exist, return an empty dict
        return {}

    # If we finish the loop and didn't find the claim
    return {}
    ...
