import pandas as pd

# 1. Load the unique recipes dataset
df = pd.read_csv('unique_recipes.csv')

# 2. Shuffle the entire dataset randomly so you get a unique selection
# Note: You can remove `random_state=42` if you want a completely different random set each time you run it.
shuffled_df = df.sample(frac=1).reset_index(drop=True)

# 3. Use a grouping and ranking strategy to interleave categories.
# This assigns a sequential counter (0, 1, 2...) to recipes inside the same cuisine category path.
shuffled_df['category_rank'] = shuffled_df.groupby('cuisine_path').cumcount()

# 4. Sort by the rank.
# This rearranges the rows so that the 1st recipe of every single cuisine type comes first, 
# followed by the 2nd recipe of every cuisine type, etc. 
diversified_df = shuffled_df.sort_values(by='category_rank')

# 5. Extract the top 50 recipes from this evenly mixed sequence
diversified_50_df = diversified_df.head(50).drop(columns=['category_rank'])

# 6. Save the final diversified subset to a new CSV file
diversified_50_df.to_csv('diversified_50_recipes2.csv', index=False)

print(f"Successfully generated a diversified dataset with {len(diversified_50_df)} recipes!")