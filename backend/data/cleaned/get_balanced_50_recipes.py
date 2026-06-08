import pandas as pd

# 1. Load the unique recipes dataset
df_unique = pd.read_csv('unique_recipes.csv')

# 2. Extract the high-level category from the path string
def get_top_category(path):
    if pd.isna(path):
        return 'Unknown'
    parts = [p for p in path.split('/') if p]
    return parts[0] if parts else 'Unknown'

df_unique['top_category'] = df_unique['cuisine_path'].apply(get_top_category)

# 3. Determine the available pool counts per category
counts_dict = df_unique['top_category'].value_counts().to_dict()
categories = list(counts_dict.keys())

# 4. Allocate exactly 50 slots using a fair-share round-robin loop
allocated = {cat: 0 for cat in categories}
remaining_slots = 50

while remaining_slots > 0:
    # Identify categories that still have available unsampled recipes
    available_cats = [cat for cat in categories if allocated[cat] < counts_dict[cat]]
    if not available_cats:
        break
        
    # Find the current minimum allocation among available categories to maintain balance
    min_val = min(allocated[cat] for cat in available_cats)
    eligible_cats = [cat for cat in available_cats if allocated[cat] == min_val]
    
    for cat in eligible_cats:
        if remaining_slots > 0:
            allocated[cat] += 1
            remaining_slots -= 1
        else:
            break

# 5. Sample randomly from each category based on the computed balanced allocation
sampled_chunks = []
for cat, n_to_sample in allocated.items():
    if n_to_sample > 0:
        cat_df = df_unique[df_unique['top_category'] == cat]
        # Use a random_state for reproducible results
        sampled_chunks.append(cat_df.sample(n=n_to_sample, random_state=42))

# 6. Combine chunks and shuffle the final dataset to mix the categories
balanced_50_df = pd.concat(sampled_chunks).sample(frac=1, random_state=42).reset_index(drop=True)

# 7. Print the newly balanced category breakdown
print("--- Balanced 50 Dataset Distribution ---")
print(balanced_50_df['top_category'].value_counts())

# 8. Drop the temporary category column and save the clean 50-row file
balanced_50_df.drop(columns=['top_category']).to_csv('balanced_50_recipes.csv', index=False)