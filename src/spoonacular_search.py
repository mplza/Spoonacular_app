import argparse
import json
from dotenv import load_dotenv

from src.spoonacular_client import search_recipes_by_ingredients

def main():
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="Search Spoonacular recipes by ingredients"
    )
    parser.add_argument(
        "--ingredients",
        required=True,
        help="Comma-separated ingredient list, e.g. tomato,mozzarella,basil",
    )
    parser.add_argument(
        "--number", type=int, default=5, help="How many recipes to return"
    )
    args = parser.parse_args()

    results = search_recipes_by_ingredients(args.ingredients, args.number)
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
