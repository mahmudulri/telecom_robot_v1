from fastapi import HTTPException

def format_number(number: str):
    number = number.strip()

    if number.startswith("0"):
        if len(number) != 10:
            raise HTTPException(status_code=400, detail="Invalid number")
        number = number[1:]
    else:
        if len(number) != 9:
            raise HTTPException(status_code=400, detail="Invalid number")

    return number