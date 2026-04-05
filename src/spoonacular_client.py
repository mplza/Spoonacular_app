import os
from typing import Any

import requests

API_BASE_URL = "https://api.spoonacular.com/recipes/findByIngredients"
COMPLEX_SEARCH_URL = "https://api.spoonacular.com/recipes/complexSearch"


def get_api_key() -> str:
    api_key = os.getenv("SPOONACULAR_API_KEY", "")
    if not api_key:
        raise ValueError("SPOONACULAR_API_KEY is missing. Add it to your .env file.")
    return api_key


def search_recipes_by_ingredients(ingredients: str, number: int = 5) -> list[dict[str, Any]]:
    api_key = get_api_key()

    response = requests.get(
        API_BASE_URL,
        params={
            "ingredients": ingredients,
            "number": number,
            "ranking": 1,
            "ignorePantry": True,
            "apiKey": api_key,
        },
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, list):
        raise ValueError("Unexpected Spoonacular response format.")
    return payload


def parse_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def search_filtered_recipe_ids(
    ingredients: str,
    diet: str | None = None,
    intolerances: str | None = None,
    number: int = 100,
) -> set[int]:
    api_key = get_api_key()
    parsed_intolerances = parse_csv(intolerances)

    params: dict[str, Any] = {
        "includeIngredients": ingredients,
        "number": number,
        "apiKey": api_key,
    }

    if diet:
        params["diet"] = diet
    if parsed_intolerances:
        params["intolerances"] = ",".join(parsed_intolerances)

    response = requests.get(COMPLEX_SEARCH_URL, params=params, timeout=30)
    response.raise_for_status()
    payload = response.json()
    results = payload.get("results", [])
    if not isinstance(results, list):
        raise ValueError("Unexpected Spoonacular filtered response format.")

    return {item.get("id") for item in results if item.get("id") is not None}


def get_recipe_details(recipe_id: int) -> dict[str, Any]:
    api_key = get_api_key()
    details_url = f"https://api.spoonacular.com/recipes/{recipe_id}/information"

    response = requests.get(
        details_url,
        params={
            "includeNutrition": True,
            "apiKey": api_key,
        },
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()

    nutrients = payload.get("nutrition", {}).get("nutrients", [])
    calories = None
    for nutrient in nutrients:
        if nutrient.get("name") == "Calories":
            amount = nutrient.get("amount")
            unit = nutrient.get("unit", "")
            if amount is not None:
                calories = f"{round(float(amount))} {unit}".strip()
            break

    return {
        "id": payload.get("id"),
        "title": payload.get("title"),
        "readyInMinutes": payload.get("readyInMinutes"),
        "servings": payload.get("servings"),
        "calories": calories,
        "sourceUrl": payload.get("sourceUrl"),
        "summary": payload.get("summary"),
    }


def get_estimated_kcal_per_serving(recipe_id: int) -> str | None:
    details = get_recipe_details(recipe_id)
    calories = details.get("calories")
    if not calories:
        return None
    return str(calories)


def simplify_recipe(recipe: dict[str, Any]) -> dict[str, Any]:
    used = [item.get("name", "") for item in recipe.get("usedIngredients", []) if item.get("name")]
    missed = [item.get("name", "") for item in recipe.get("missedIngredients", []) if item.get("name")]

    return {
        "id": recipe.get("id"),
        "title": recipe.get("title"),
        "image": recipe.get("image"),
        "likes": recipe.get("likes", 0),
        "usedIngredientCount": recipe.get("usedIngredientCount", 0),
        "missedIngredientCount": recipe.get("missedIngredientCount", 0),
        "usedIngredients": used,
        "missedIngredients": missed,
    }
