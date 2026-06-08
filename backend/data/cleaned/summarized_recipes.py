import pandas as pd
import requests
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

# 1. Load your balanced 80 recipes dataset
input_filename = "balanced_80_recipes.csv"
output_filename = "balanced_80_recipes_with_summary.csv"
df = pd.read_csv(input_filename)

# 2. Configuration for your custom API endpoint
API_URL = "http://192.168.1.124:11434/api/chat"  # Replace with your actual custom endpoint URL if different
MODEL_NAME = "qwen3-coder:30b"             # Adjust model name string to match your setup exactly

def fetch_summary_from_llm(row):
    """Sends a request to the custom API endpoint to get a one-line recipe summary."""
    
    # Construct a clean, informative prompt using the recipe's data fields
    prompt = (
        f"Recipe Name: {row.get('recipe_name', 'Unknown')}\n"
        f"Total Time: {row.get('total_time', 'Unknown')}\n"
        f"Cuisine Path: {row.get('cuisine_path', 'Unknown')}\n"
        f"Ingredients: {row.get('ingredients', '')}\n"
        f"Directions: {row.get('directions', '')}\n\n"
        "Task: Based on the provided recipe details, write a concise, one-line summary. "
        "Highlight the main protein/ingredient, expected flavor/style, ease of preparation, or speed. "
        "Strict Rule: Return ONLY the one-line summary sentence. Do not include any introductory remarks, "
        "markdown formatting, quotes, or conversational text. "
        "Example Output: Quick and beginner-friendly chicken recipe that can be prepared in under 25 minutes using common pantry ingredients."
    )
    
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "stream": False,  # Keep stream False so we get the complete string back at once
        "options": {
            "temperature": 0.3  # Lower temperature makes the model more concise and rule-abiding
        }
    }
    
    try:
        response = requests.post(API_URL, json=payload, timeout=60)
        if response.status_code == 200:
            response_data = response.json()
            # Extract content text safely based on standard Ollama API structure
            summary = response_data['message']['content'].strip()
            # Clean up any accidental enclosing quotes the LLM might have generated
            summary = summary.strip('"').strip("'")
            return row.name, summary
        else:
            return row.name, f"Error: API returned status code {response.status_code}"
    except Exception as e:
        return row.name, f"Error: {str(e)}"

# 3. Process the recipes concurrently to drastically reduce processing time
print(f"Starting summary generation for {len(df)} recipes using {MODEL_NAME}...")

# Create a dictionary to hold results mapped by their dataframe index position
summaries_dict = {}

# max_workers sets how many parallel API calls run at once. 
# Adjust this based on your GPU vRAM and concurrent processing capabilities.
with ThreadPoolExecutor(max_workers=4) as executor:
    # Submit all rows to the thread pool
    futures = {executor.submit(fetch_summary_from_llm, row): row for _, row in df.iterrows()}
    
    # Track completion progress
    for count, future in enumerate(as_completed(futures), 1):
        idx, summary_text = future.result()
        summaries_dict[idx] = summary_text
        print(f"Progress: {count}/{len(df)} summaries completed.", end="\r")

print("\nAll API requests finished! Mapping summaries to the dataframe...")

# 4. Map the collected summaries back to the original order, add the column, and save
df['summary'] = df.index.map(summaries_dict)
df.to_csv(output_filename, index=False)

print(f"Success! The file has been saved as: {output_filename}")