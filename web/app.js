const form = document.getElementById('search-form');
const statusEl = document.getElementById('status');
const resultsEl = document.getElementById('results');
const template = document.getElementById('recipe-template');
const detailsModal = document.getElementById('details-modal');
const detailsTitle = document.getElementById('details-title');
const detailsContent = document.getElementById('details-content');
const closeModalBtn = document.getElementById('close-modal');

function formatValue(value, fallback = 'Not available') {
  if (value === null || value === undefined || value === '') {
    return fallback;
  }
  return value;
}

function renderDetails(detail) {
  detailsTitle.textContent = detail.title || 'Recipe details';
  detailsContent.innerHTML = `
    <div class="details-grid">
      <div class="details-item">
        <p class="details-key">Ready in</p>
        <p class="details-value">${formatValue(detail.readyInMinutes, 'Unknown')} min</p>
      </div>
      <div class="details-item">
        <p class="details-key">Calories</p>
        <p class="details-value">${formatValue(detail.calories)}</p>
      </div>
      <div class="details-item">
        <p class="details-key">Servings</p>
        <p class="details-value">${formatValue(detail.servings, 'Unknown')}</p>
      </div>
      <div class="details-item">
        <p class="details-key">Recipe ID</p>
        <p class="details-value">${formatValue(detail.id, '-')}</p>
      </div>
    </div>
    ${detail.sourceUrl ? `<a class="source-link" href="${detail.sourceUrl}" target="_blank" rel="noopener noreferrer">Open full instructions</a>` : ''}
  `;
}

async function openDetails(recipeId) {
  detailsTitle.textContent = 'Loading details...';
  detailsContent.textContent = '';
  detailsModal.showModal();

  try {
    const response = await fetch(`/api/recipes/${recipeId}`);
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || 'Failed to load recipe details.');
    }
    renderDetails(data);
  } catch (error) {
    detailsTitle.textContent = 'Error';
    detailsContent.textContent = `Could not load details: ${error.message}`;
  }
}

function renderRecipe(recipe, index) {
  const node = template.content.cloneNode(true);
  const article = node.querySelector('.card');
  article.style.animationDelay = `${index * 60}ms`;

  node.querySelector('.card-image').src = recipe.image || 'https://placehold.co/400x300?text=No+Image';
  node.querySelector('.card-title').textContent = recipe.title || 'Untitled';
  node.querySelector('.meta').textContent = `${recipe.likes || 0} likes | used: ${recipe.usedIngredientCount || 0} | missing: ${recipe.missedIngredientCount || 0}`;
  node.querySelector('.used').textContent =
    recipe.usedIngredients && recipe.usedIngredients.length
      ? recipe.usedIngredients.join(', ')
      : 'None';
  node.querySelector('.missed').textContent =
    recipe.missedIngredients && recipe.missedIngredients.length
      ? recipe.missedIngredients.join(', ')
      : 'None';
  node.querySelector('.kcal').textContent = recipe.estimatedKcalPerServing || 'Not available';

  const detailsButton = node.querySelector('.details-button');
  detailsButton.addEventListener('click', () => {
    if (!recipe.id) {
      setStatus('Recipe ID is missing for this item.', true);
      return;
    }
    openDetails(recipe.id);
  });

  return node;
}

function setStatus(text, isError = false) {
  statusEl.textContent = text;
  statusEl.style.color = isError ? '#9f1239' : '#5b5f67';
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();

  const ingredients = document.getElementById('ingredients').value.trim();
  const number = Number(document.getElementById('number').value || 6);
  const diet = document.getElementById('diet').value.trim();
  const intolerances = document.getElementById('intolerances').value.trim();
  const matchModeInput = document.querySelector('input[name="match-mode"]:checked');
  const matchMode = matchModeInput ? matchModeInput.value : 'flexible';

  if (!ingredients) {
    setStatus('Please enter ingredients.', true);
    return;
  }

  setStatus('Loading recipes...');
  resultsEl.innerHTML = '';

  try {
    const response = await fetch('/api/recipes/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        ingredients,
        number,
        diet: diet || null,
        match_mode: matchMode,
        intolerances: intolerances || null,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      const message = data.detail || 'Request failed.';
      throw new Error(message);
    }

    if (!data.recipes || data.recipes.length === 0) {
      setStatus('No recipes found for this input. Try different ingredients.');
      return;
    }

    data.recipes.forEach((recipe, index) => {
      resultsEl.appendChild(renderRecipe(recipe, index));
    });

    const filterParts = [];
    if (data.match_mode) {
      filterParts.push(`mode: ${data.match_mode}`);
    }
    if (data.diet) {
      filterParts.push(`diet: ${data.diet}`);
    }
    if (data.intolerances) {
      filterParts.push(`intolerances: ${data.intolerances}`);
    }
    const filterLabel = filterParts.length ? ` | filters: ${filterParts.join(' | ')}` : '';
    setStatus(`Found ${data.recipes.length} recipes for: ${data.ingredients}${filterLabel}`);
  } catch (error) {
    setStatus(`Error: ${error.message}`, true);
  }
});

closeModalBtn.addEventListener('click', () => {
  detailsModal.close();
});

detailsModal.addEventListener('click', (event) => {
  const rect = detailsModal.getBoundingClientRect();
  const clickedOutside =
    event.clientX < rect.left ||
    event.clientX > rect.right ||
    event.clientY < rect.top ||
    event.clientY > rect.bottom;

  if (clickedOutside) {
    detailsModal.close();
  }
});
