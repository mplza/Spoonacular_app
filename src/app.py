from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import requests

from src.spoonacular_client import (
    get_estimated_kcal_per_serving,
    get_recipe_details,
    search_filtered_recipe_ids,
    search_recipes_by_ingredients,
    simplify_recipe,
)

load_dotenv()

app = FastAPI(title="Recipe Finder App")

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")


class SearchRequest(BaseModel):
    ingredients: str = Field(min_length=1, description="Comma-separated ingredient list")
    number: int = Field(default=6, ge=1, le=20)
    diet: str | None = Field(default=None, description="Optional diet filter")
    match_mode: str = Field(default="flexible", pattern="^(flexible|strict)$")
    intolerances: str | None = Field(
        default=None,
        description="Optional comma-separated intolerances",
    )


@app.get("/")
def index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/recipes/search")
def search(payload: SearchRequest) -> dict[str, object]:
    try:
        strict_only = payload.match_mode == "strict"
        has_filters = bool(payload.diet or payload.intolerances or strict_only)
        multiplier = 8 if strict_only else 5
        base_number = payload.number if not has_filters else min(max(payload.number * multiplier, 30), 100)

        results = search_recipes_by_ingredients(payload.ingredients, base_number)

        if has_filters:
            allowed_ids = search_filtered_recipe_ids(
                ingredients=payload.ingredients,
                diet=payload.diet,
                intolerances=payload.intolerances,
                number=100,
            )
            results = [item for item in results if item.get("id") in allowed_ids]

        if strict_only:
            results = [item for item in results if int(item.get("missedIngredientCount", 0)) == 0]

        simplified = [simplify_recipe(item) for item in results]
        simplified = simplified[: payload.number]

        for recipe in simplified:
            recipe_id = recipe.get("id")
            if recipe_id is None:
                recipe["estimatedKcalPerServing"] = None
                continue
            try:
                recipe["estimatedKcalPerServing"] = get_estimated_kcal_per_serving(int(recipe_id))
            except Exception:
                recipe["estimatedKcalPerServing"] = None

        return {
            "ingredients": payload.ingredients,
            "count": len(simplified),
            "diet": payload.diet,
            "match_mode": payload.match_mode,
            "intolerances": payload.intolerances,
            "recipes": simplified,
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except requests.HTTPError as exc:
        detail = "Spoonacular request failed"
        if exc.response is not None and exc.response.text:
            detail = exc.response.text[:400]
        raise HTTPException(status_code=502, detail=detail)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {exc}")


@app.get("/api/recipes/{recipe_id}")
def recipe_detail(recipe_id: int) -> dict[str, object]:
    try:
        return get_recipe_details(recipe_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except requests.HTTPError as exc:
        detail = "Spoonacular detail request failed"
        if exc.response is not None and exc.response.text:
            detail = exc.response.text[:400]
        raise HTTPException(status_code=502, detail=detail)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {exc}")
