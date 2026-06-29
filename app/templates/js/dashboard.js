let currentDishId = null;

// Agregar event listeners a las filas de platos
document.addEventListener('DOMContentLoaded', function() {
    const dishRows = document.querySelectorAll('.dish-row');
    dishRows.forEach(row => {
        row.addEventListener('click', function() {
            const dishId = this.getAttribute('data-dish-id');
            openDishModal(dishId);
        });
    });
});

// Abrir modal con detalles del plato
async function openDishModal(dishId) {
    currentDishId = dishId;
    const modal = document.getElementById('dishModal');
    const modalBody = document.getElementById('modalBody');
    
    modal.classList.add('show');
    modalBody.innerHTML = '<div class="loading">Cargando detalles del plato...</div>';
    
    try {
        const response = await fetch(`/api/v1/dishes/${dishId}`);
        
        if (!response.ok) {
            throw new Error('No se pudo cargar el plato');
        }
        
        const dish = await response.json();
        
        // Obtener información nutricional
        let nutritionInfo = '';
        try {
            const nutResponse = await fetch(`/api/v1/dishes/${dishId}/nutrition`);
            if (nutResponse.ok) {
                const nutrition = await nutResponse.json();
                nutritionInfo = formatNutritionInfo(nutrition);
            }
        } catch (e) {
            console.log('No se pudo cargar información nutricional');
        }
        
        // Renderizar contenido del modal
        const content = formatDishDetail(dish, nutritionInfo);
        document.getElementById('modalTitle').textContent = dish.name;
        modalBody.innerHTML = content;
    } catch (error) {
        modalBody.innerHTML = `<div class="error">❌ Error al cargar los detalles: ${error.message}</div>`;
    }
}

// Cerrar modal
function closeDishModal() {
    const modal = document.getElementById('dishModal');
    modal.classList.remove('show');
    currentDishId = null;
}

// Borrar plato
async function deleteDish() {
    if (!currentDishId) return;
    
    if (!confirm('¿Está seguro de que desea borrar este plato? Esta acción no se puede deshacer.')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/v1/dishes/${currentDishId}`, {
            method: 'DELETE',
        });
        
        if (!response.ok) {
            throw new Error('No se pudo borrar el plato');
        }
        
        // Mostrar mensaje de éxito
        const modalBody = document.getElementById('modalBody');
        modalBody.innerHTML = '<div class="success">✅ Plato borrado correctamente. Recargando página...</div>';
        
        // Recargar página después de 1.5 segundos
        setTimeout(() => {
            location.reload();
        }, 1500);
    } catch (error) {
        alert(`Error al borrar el plato: ${error.message}`);
    }
}

// Formatear información nutricional
function formatNutritionInfo(nutrition) {
    if (!nutrition) return '';
    
    const items = [];
    if (nutrition.calories) items.push(`Calorías: ${nutrition.calories.toFixed(2)} kcal`);
    if (nutrition.protein) items.push(`Proteínas: ${nutrition.protein.toFixed(2)}g`);
    if (nutrition.carbs) items.push(`Carbohidratos: ${nutrition.carbs.toFixed(2)}g`);
    if (nutrition.fat) items.push(`Grasas: ${nutrition.fat.toFixed(2)}g`);
    if (nutrition.fiber) items.push(`Fibra: ${nutrition.fiber.toFixed(2)}g`);
    
    return items.join(' | ');
}

// Formatear detalles del plato
function formatDishDetail(dish, nutritionInfo) {
    let html = '';
    
    // Información básica
    html += '<div class="dish-detail-section">';
    html += '<h3>Información General</h3>';
    html += '<div class="dish-detail-info">';
    
    if (dish.description) {
        html += `<div class="info-item"><label>Descripción</label><value>${dish.description}</value></div>`;
    }
    if (dish.dish_type) {
        html += `<div class="info-item"><label>Tipo</label><value>${dish.dish_type}</value></div>`;
    }
    if (dish.difficulty) {
        html += `<div class="info-item"><label>Dificultad</label><value>${dish.difficulty}</value></div>`;
    }
    if (dish.season) {
        html += `<div class="info-item"><label>Temporada</label><value>${dish.season}</value></div>`;
    }
    if (dish.servings_base) {
        html += `<div class="info-item"><label>Porciones</label><value>${dish.servings_base}</value></div>`;
    }
    if (dish.prep_time_minutes) {
        html += `<div class="info-item"><label>Tiempo Prep</label><value>${dish.prep_time_minutes} min</value></div>`;
    }
    if (dish.cook_time_minutes) {
        html += `<div class="info-item"><label>Tiempo Cocción</label><value>${dish.cook_time_minutes} min</value></div>`;
    }
    
    html += '</div></div>';
    
    // Información nutricional
    if (nutritionInfo) {
        html += '<div class="dish-detail-section">';
        html += '<h3>Información Nutricional</h3>';
        html += `<div style="background-color: #f9f9f9; padding: 12px; border-radius: 4px; font-size: 14px; color: #333;">`;
        html += nutritionInfo;
        html += '</div></div>';
    }
    
    // Ingredientes
    if (dish.ingredients && dish.ingredients.length > 0) {
        html += '<div class="dish-detail-section">';
        html += '<h3>Ingredientes</h3>';
        html += '<ul class="ingredients-list">';
        dish.ingredients.forEach(ing => {
            const quantity = ing.quantity ? `${ing.quantity} ${ing.unit || ''}` : 'Sin cantidad';
            html += `<li><strong>${ing.name_ini}</strong> - ${quantity}</li>`;
        });
        html += '</ul></div>';
    }
    
    // Pasos
    if (dish.steps && dish.steps.length > 0) {
        html += '<div class="dish-detail-section">';
        html += '<h3>Pasos de Preparación</h3>';
        html += '<ol class="steps-list">';
        dish.steps.forEach(step => {
            const time = step.time_minutes ? ` (${step.time_minutes} min)` : '';
            html += `<li><strong>Paso ${step.step_order}:</strong> ${step.instruction}${time}</li>`;
        });
        html += '</ol></div>';
    }
    
    // Instrucciones
    if (dish.instructions) {
        html += '<div class="dish-detail-section">';
        html += '<h3>Instrucciones</h3>';
        html += `<div style="background-color: #f9f9f9; padding: 12px; border-radius: 4px; font-size: 14px; color: #333; line-height: 1.6;">${dish.instructions}</div>`;
        html += '</div>';
    }
    
    return html;
}

// Cerrar modal al hacer clic fuera de él
window.onclick = function(event) {
    const modal = document.getElementById('dishModal');
    if (event.target == modal) {
        closeDishModal();
    }
}
