// Основной JavaScript для Task Manager

document.addEventListener('DOMContentLoaded', function() {
    // Автоматическое скрытие уведомлений через 5 секунд
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
    
    // Обновление статистики через API
    updateStats();
    
    // Плавная анимация при загрузке карточек
    const cards = document.querySelectorAll('.card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            card.style.transition = 'all 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100);
    });
});

// Функция обновления статистики через API
async function updateStats() {
    try {
        const response = await fetch('/api/stats');
        const stats = await response.json();
        
        const totalElement = document.getElementById('total-tasks');
        const completedElement = document.getElementById('completed-tasks');
        const pendingElement = document.getElementById('pending-tasks');
        
        if (totalElement) totalElement.textContent = stats.total_tasks;
        if (completedElement) completedElement.textContent = stats.completed_tasks;
        if (pendingElement) pendingElement.textContent = stats.pending_tasks;
        
    } catch (error) {
        console.log('Не удалось обновить статистику:', error);
    }
}

// Подтверждение удаления задачи
function confirmDelete(taskTitle) {
    return confirm(`Вы уверены, что хотите удалить задачу "${taskTitle}"?`);
}
