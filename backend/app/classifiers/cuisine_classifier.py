from abc import ABC
from abc import abstractmethod
from app.providers.llm.qwen_provider import QwenProvider

# class CuisineClassifier:

#     def __init__(self):

#         self.llm = QwenProvider()

#     def classify(
#         self,
#         recipe_name: str,
#         ingredients: list[str],
#         directions: list[str]
#     ):

#         prompt = f"""
# You are a professional food expert.

# Classify this recipe into ONE cuisine.

# Possible cuisines:

# Indian
# Chinese
# Italian
# Mexican
# Thai
# Japanese
# French
# Mediterranean
# American
# Middle Eastern
# Korean
# Vietnamese
# Spanish
# Other

# Recipe Name:
# {recipe_name}

# Ingredients:
# {ingredients[:30]}

# Directions:
# {directions[:10]}

# Return ONLY JSON.

# {{
#     "cuisine": "...",
#     "confidence": 0.95
# }}
# """

#         response = self.llm.generate(prompt)

#         return response



class CuisineClassifier:

    def __init__(self):

        self.llm = QwenProvider()

    def classify(
        self,
        recipe_name: str,
        ingredients: list[str],
        directions: list[str]
    ) -> dict:

        prompt = f"""
You are a cuisine classification expert.

Classify the following recipe into ONE cuisine.

Allowed cuisines:

Indian
Chinese
Italian
Mexican
Thai
Japanese
French
Mediterranean
American
Middle Eastern
Korean
Vietnamese
Spanish
Other

Recipe Name:
{recipe_name}

Ingredients:
{ingredients[:30]}

Directions:
{directions[:10]}

Return ONLY valid JSON.

Output format : {{
    "cuisine": "",
    "confidence": 0.0
}}
"""
        return self.llm.generate_json(
            prompt=prompt,
            temperature=0.1
        )