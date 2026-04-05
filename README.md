# Recipe Radar Web App

This project is a web app that searches recipes through Spoonacular APIs:
- `GET https://api.spoonacular.com/recipes/findByIngredients`
- `GET https://api.spoonacular.com/recipes/{id}/information`

## Features

- Browser form to search by ingredients.
- Ingredient match mode selector: `flexible` or `strict`.
- Optional diet filter (for example: vegetarian, vegan, ketogenic).
- Optional allergen/intolerance filter (for example: dairy, gluten, peanut).
- Backend proxy for Spoonacular requests (API key stays server-side).
- Recipe cards with used and missing ingredients.
- Recipe cards include estimated kcal per serving.
- Recipe details view with cooking time and calories.
- CLI test command for quick terminal usage.

- See the live app hosted on Render here: https://recipe-radar-g9gm.onrender.com/

## Tech Stack

- FastAPI
- Vanilla JavaScript + HTML + CSS
- requests
- python-dotenv

## Project Files

- `src/app.py` - FastAPI server and API endpoints
- `src/spoonacular_client.py` - Spoonacular request logic
- `src/spoonacular_search.py` - CLI test script
- `web/index.html` - UI structure
- `web/styles.css` - styles
- `web/app.js` - frontend logic
- `.env.example` - environment variable template

## Run Locally

1. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

2. Create `.env`:

```bash
cp .env.example .env
```

3. Add your key to `.env`:

```bash
SPOONACULAR_API_KEY=your_key_here
```

4. Start the app:

```bash
python -m uvicorn src.app:app --reload
```

5. Open:

```text
http://127.0.0.1:8000
```

## API Endpoints

- `GET /api/health` - health check
- `POST /api/recipes/search` - ingredient search
- `GET /api/recipes/{recipe_id}` - recipe details (includes ready time and calories)

Example payload for search:

```json
{
  "ingredients": "tomato,mozzarella,basil",
  "number": 6,
  "match_mode": "flexible",
  "diet": "vegetarian",
  "intolerances": "gluten,dairy"
}
```

`match_mode` supports `flexible` (allows missing ingredients) and `strict` (listed ingredients only).
Both `diet` and `intolerances` are optional.

## CLI Test

```bash
python src/spoonacular_search.py --ingredients "chicken,tomato" --number 3
```

## Deploy on Render

This repository includes `render.yaml`, `runtime.txt`, and `.gitignore` to support free-tier deployment on Render.

1. Push this project to GitHub:

```bash
cd live-api-etl-dashboard
git init
git add .
git commit -m "Prepare Recipe Radar for Render"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

2. In Render:
1. Open the Render dashboard.
2. Click `New +`.
3. Select `Blueprint` (recommended, uses `render.yaml`).
4. Connect your GitHub account and choose your repository.
5. Confirm service creation.

3. Add required environment variable in Render:
1. Open your service settings.
2. Go to `Environment`.
3. Add `SPOONACULAR_API_KEY` with your real API key.

4. Deploy and test:
1. Trigger deploy (or wait for auto-deploy).
2. Open your Render URL.
3. Test health endpoint:

```text
https://<your-service>.onrender.com/api/health
```

Expected response:

```json
{"status":"ok"}
```

Notes:
- Free tier services may spin down when idle and wake up on the next request.
- Keep `.env` local only; never commit real API keys.
