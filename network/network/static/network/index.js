document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.like-btn').forEach(button => {
        button.addEventListener('click', () => handleLikeToggle(button));
    });
});

function handleLikeToggle(button) {
    const postId = button.dataset.postId;
    const isLiked = button.dataset.liked === 'true';
    const endpoint = isLiked ? `/unlike/${postId}` : `/like/${postId}`;

    fetch(endpoint, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Content-Type': 'application/json'
        }
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return response.json();
    })
    .then(data => {
        const newLikedState = !isLiked;
        button.dataset.liked = newLikedState.toString();
        button.textContent = newLikedState ? 'Unlike' : 'Like';

        const postCard = button.closest('.post');
        const likesCountEl = postCard.querySelector('.likes-count');
        likesCountEl.textContent = `Likes: ${data.likes_count}`;
    })
    .catch(error => console.error('Error toggling like:', error));
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

