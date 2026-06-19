// Initialisation des graphiques avec Chart.js
document.addEventListener('DOMContentLoaded', function () {
    const visitsChart = new Chart(document.getElementById('visitsChart'), {
        type: 'line',
        data: {
            labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            datasets: [{
                label: 'Visites',
                data: [65, 59, 80, 81, 56, 55],
                borderColor: '#10B981',
                fill: false,
            }]
        },
    });

    const destinationsChart = new Chart(document.getElementById('destinationsChart'), {
        type: 'bar',
        data: {
            labels: ['Mont Cameroun', 'Kribi', 'Foumban', 'Limbe'],
            datasets: [{
                label: 'Visites',
                data: [12, 19, 3, 5],
                backgroundColor: '#10B981',
            }]
        },
    });

    const bookingsChart = new Chart(document.getElementById('bookingsChart'), {
        type: 'pie',
        data: {
            labels: ['Confirmées', 'En attente', 'Annulées'],
            datasets: [{
                label: 'Réservations',
                data: [30, 10, 5],
                backgroundColor: ['#10B981', '#FBBF24', '#EF4444'],
            }]
        },
    });
});