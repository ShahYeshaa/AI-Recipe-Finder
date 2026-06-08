from app.classifiers.cuisine_classifier import (
    CuisineClassifier
)

classifier = CuisineClassifier()

result = classifier.classify(
    recipe_name="Dumplings",
    ingredients=[
        "cabbage",
        "ginger",
        "garlic",
        "soy sauce"
    ],
    directions=[
        "Prepare dough",
        "Boil water"
    ]
)

print(result)