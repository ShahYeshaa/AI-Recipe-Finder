import ast
import re
import json
import pandas as pd


def safe_list(value):

    if value is None or pd.isna(value):
        return []

    # already list
    if isinstance(value, list):
        return value

    try:
        # try JSON first (MOST COMMON FIX)
        if isinstance(value, str):
            value = value.strip()

            try:
                parsed = json.loads(value)
                if isinstance(parsed, list):
                    return parsed
            except:
                pass

            # fallback to python literal
            parsed = ast.literal_eval(value)
            if isinstance(parsed, list):
                return parsed

    except Exception:
        pass

    # last fallback: comma-separated string
    if isinstance(value, str):
        return [x.strip() for x in value.split(",") if x.strip()]

    return []


def safe_dict(value):

    if value is None or pd.isna(value):
        return {}

    # already dict
    if isinstance(value, dict):
        return value

    try:
        if isinstance(value, str):
            value = value.strip()

            try:
                parsed = json.loads(value)
                if isinstance(parsed, dict):
                    return parsed
            except:
                pass

            parsed = ast.literal_eval(value)
            if isinstance(parsed, dict):
                return parsed

    except Exception:
        pass

    return {}


def parse_time(value):

    if pd.isna(value):
        return None

    text = str(value).lower()

    hours = 0
    minutes = 0

    hour_match = re.search(
        r"(\d+)\s*(hr|hrs|hour|hours)",
        text
    )

    minute_match = re.search(
        r"(\d+)\s*(min|mins|minute|minutes)",
        text
    )

    if hour_match:
        hours = int(hour_match.group(1))

    if minute_match:
        minutes = int(minute_match.group(1))

    total_minutes = (hours * 60) + minutes

    return total_minutes if total_minutes > 0 else None


def determine_difficulty(
    total_time,
    ingredient_count,
    step_count
):

    # fallback
    if total_time is None:
        total_time = 60

    if ingredient_count is None:
        ingredient_count = 0

    if step_count is None:
        step_count = 0

    score = 0

    # time weight
    if total_time <= 30:
        score += 1
    elif total_time <= 60:
        score += 2
    else:
        score += 3

    # steps weight
    if step_count <= 5:
        score += 1
    elif step_count <= 10:
        score += 2
    else:
        score += 3

    # ingredients weight (IMPORTANT ADDITION)
    if ingredient_count <= 6:
        score += 1
    elif ingredient_count <= 12:
        score += 2
    else:
        score += 3

    # final classification
    if score <= 3:
        return "Easy"
    elif score <= 6:
        return "Medium"
    else:
        return "Hard"
    
def parse_nutrition_row(nutrition_str):
    # Return an empty dictionary if the row is missing or empty
    if pd.isna(nutrition_str) or not isinstance(nutrition_str, str):
        return {}
    
    row_dict = {}
    
    # Split on a comma only if it is followed by spaces and a Capital Letter.
    # This prevents splitting up high percentages with commas (e.g., "1,426%")
    parts = re.split(r',\s+(?=[A-Z])', nutrition_str)
    
    for part in parts:
        part = part.strip()
        if not part:
            continue
        
        # Pattern 1: Matches [Nutrient Name] [Value] [Percentage]% 
        # e.g., "Total Fat 18g 23%" or "Vitamin C 285mg 1,426%"
        match_with_pct = re.match(r'^([A-Za-z\s]+)\s+(\d+(?:\.\d+)?[a-zA-Z]+)\s+(\d[\d,]*%)', part)
        
        if match_with_pct:
            nutrient_name = match_with_pct.group(1).strip()
            value = match_with_pct.group(2).strip()
            percentage = match_with_pct.group(3).strip()
            row_dict[nutrient_name] = [value, percentage]
        else:
            # Pattern 2: Matches [Nutrient Name] [Value] without a percentage
            # e.g., "Total Sugars 40g" or "Protein 4g"
            match_no_pct = re.match(r'^([A-Za-z\s]+)\s+(\d+(?:\.\d+)?[a-zA-Z]+)', part)
            if match_no_pct:
                nutrient_name = match_no_pct.group(1).strip()
                value = match_no_pct.group(2).strip()
                row_dict[nutrient_name] = [value, None]  # Use None where percentage is missing
                
    return row_dict