document.addEventListener('DOMContentLoaded', function() {
    const mediaSelect = document.querySelector('#id_media_type');
    
    function toggleFields() {
        const type = mediaSelect.value;
        const imageGroup = document.querySelector('.group-image');
        const videoGroup = document.querySelector('.group-video');

        if (type === 'image') {
            imageGroup.style.display = 'block';
            videoGroup.style.display = 'none';
        } else {
            imageGroup.style.display = 'none';
            videoGroup.style.display = 'block';
        }
    }

    if (mediaSelect) {
        mediaSelect.addEventListener('change', toggleFields);
        toggleFields(); // Run on page load
    }
});