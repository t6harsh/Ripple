import os
import random

def get_random_api_key() -> str:
    """
    Parses GOOGLE_API_KEY from environment, splitting by commas if multiple
    keys are provided. Returns a random key to distribute API rate limit load.
    """
    keys_str = os.getenv("GOOGLE_API_KEY", "")
    keys = [k.strip() for k in keys_str.split(",") if k.strip()]
    
    if not keys:
        raise ValueError("No GOOGLE_API_KEY configured in environment.")
        
    return random.choice(keys)
