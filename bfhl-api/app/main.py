from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Any
import os, re

app = FastAPI()

class Payload(BaseModel):
    data: List[Any]

def is_numeric_str(s: str) -> bool:
    return bool(re.fullmatch(r"\d+", s))

def is_alpha_str(s: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z]+", s))

def alternating_caps_reverse(letters: List[str]) -> str:
    letters = letters[::-1]
    out = []
    for i, ch in enumerate(letters):
        out.append(ch.upper() if i % 2 == 0 else ch.lower())
    return "".join(out)

@app.post("/bfhl")
def bfhl(payload: Payload):
    try:
        data = payload.data
        # env or hardcode your details here
        full_name = os.getenv("FULL_NAME_LOWER", "john_doe")        # must be lowercase
        dob_ddmmyyyy = os.getenv("DOB_DDMMYYYY", "17091999")
        email = os.getenv("EMAIL", "john@xyz.com")
        roll = os.getenv("ROLL_NUMBER", "ABCD123")

        evens, odds, alphas, specials = [], [], [], []
        total = 0
        letters_for_concat = []

        for item in data:
            s = str(item)

            # collect letters for the concat rule (character-wise, keep order within each item)
            for ch in s:
                if ch.isalpha():
                    letters_for_concat.append(ch)

            if is_numeric_str(s):
                n = int(s)
                (evens if n % 2 == 0 else odds).append(s)  # keep as strings
                total += n
            elif is_alpha_str(s):
                alphas.append(s.upper())
            elif len(s) == 1 and not s.isalnum():
                specials.append(s)
            # mixed tokens (e.g., "ab12", "a-b"): ignored for even/odd/alphas; specials not split per spec/examples

        concat_string = alternating_caps_reverse(letters_for_concat)

        return {
            "is_success": True,
            "user_id": f"{full_name}_{dob_ddmmyyyy}",
            "email": email,
            "roll_number": roll,
            "odd_numbers": odds,
            "even_numbers": evens,
            "alphabets": alphas,
            "special_characters": specials,
            "sum": str(total),          # sum returned as string
            "concat_string": concat_string
        }
    except Exception as e:
        # On bad input, return 400 but keep is_success false
        raise HTTPException(status_code=400, detail={"is_success": False, "error": str(e)})
