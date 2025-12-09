// Animation d'entrée des cartes
function animateCards() {
    const cards = document.querySelectorAll('.movie-card');
    cards.forEach((card, index) => {
        setTimeout(() => {
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100);
    });
}

// Afficher les recommandations
function showRecommendations(movieTitle) {
    fetch('/api/recommend', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ title: movieTitle })
    })
    .then(response => response.json())
    .then(data => {
        const modal = new bootstrap.Modal(document.getElementById('recommendationsModal'));
        const titleElement = document.getElementById('modalMovieTitle');
        const listElement = document.getElementById('recommendationsList');
        
        if (data.error) {
            listElement.innerHTML = `<div class="alert alert-danger">${data.error}</div>`;
            return;
        }
        
        // Titre du modal
        titleElement.textContent = `Films similaires à "${data.selected.title}"`;
        
        // Générer la liste des recommandations
        let html = `
            <div class="selected-movie mb-4">
                <div class="card bg-dark text-white">
                    <div class="row g-0">
                        <div class="col-md-3">
                            <img src="${data.selected.poster}" class="img-fluid rounded-start" alt="${data.selected.title}">
                        </div>
                        <div class="col-md-9">
                            <div class="card-body">
                                <h5 class="card-title">${data.selected.title} (${data.selected.year})</h5>
                                <p class="card-text">
                                    <strong>Note:</strong> ${data.selected.rating}/10<br>
                                    <strong>Genres:</strong> ${data.selected.genres.join(', ')}
                                </p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            
            <h6 class="mb-3">Recommandations basées sur l'IA:</h6>
            <div class="row g-3">
        `;
        
        data.recommendations.forEach(movie => {
            html += `
                <div class="col-md-6">
                    <div class="recommendation-card">
                        <div class="row g-0">
                            <div class="col-4">
                                <img src="${movie.poster}" class="img-fluid" alt="${movie.title}">
                            </div>
                            <div class="col-8">
                                <div class="card-body p-2">
                                    <h6 class="card-title">${movie.title}</h6>
                                    <p class="card-text small mb-1">
                                        ${movie.year} • ${movie.rating}/10<br>
                                        <span class="text-success">
                                            <i class="fas fa-chart-line me-1"></i>
                                            Similarité: ${movie.similarity}%
                                        </span>
                                    </p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        });
        
        html += '</div>';
        listElement.innerHTML = html;
        
        modal.show();
    })
    .catch(error => {
        console.error('Error:', error);
    });
}

// Filtrage des films par cluster
function filterByCluster(clusterId) {
    const allClusters = document.querySelectorAll('.cluster-section');
    const allButtons = document.querySelectorAll('.cluster-btn');
    
    // Reset
    allClusters.forEach(cluster => cluster.style.display = 'block');
    allButtons.forEach(btn => btn.classList.remove('active'));
    
    // Si un cluster spécifique est sélectionné
    if (clusterId !== 'all') {
        allClusters.forEach(cluster => {
            if (cluster.id !== `cluster-${clusterId}`) {
                cluster.style.display = 'none';
            }
        });
        
        // Activer le bouton correspondant
        const activeBtn = document.querySelector(`.cluster-btn[href="#cluster-${clusterId}"]`);
        if (activeBtn) activeBtn.classList.add('active');
    }
    
    // Scroll vers le cluster
    if (clusterId !== 'all') {
        const element = document.getElementById(`cluster-${clusterId}`);
        if (element) {
            element.scrollIntoView({ behavior: 'smooth' });
        }
    }
}

// Initialisation
document.addEventListener('DOMContentLoaded', function() {
    // Animation des cartes
    setTimeout(animateCards, 500);
    
    // Gestion des filtres
    const filterButtons = document.querySelectorAll('.cluster-btn');
    filterButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const clusterId = this.getAttribute('href').replace('#cluster-', '');
            filterByCluster(clusterId);
        });
    });
    
    // Tooltips Bootstrap
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
});

// Recherche de films
document.getElementById('searchInput')?.addEventListener('input', function(e) {
    const searchTerm = e.target.value.toLowerCase();
    const movieCards = document.querySelectorAll('.movie-card');
    
    movieCards.forEach(card => {
        const title = card.querySelector('.movie-title').textContent.toLowerCase();
        const genres = card.querySelector('.genres-container')?.textContent.toLowerCase() || '';
        
        if (title.includes(searchTerm) || genres.includes(searchTerm)) {
            card.style.display = 'block';
        } else {
            card.style.display = 'none';
        }
    });
});

// Toggle vue détaillée
function toggleDetailedView() {
    const cards = document.querySelectorAll('.movie-card');
    cards.forEach(card => {
        card.classList.toggle('detailed-view');
    });
}