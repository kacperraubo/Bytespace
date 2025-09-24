function hideView(event, className) {
    const hiddenViewEl = document.querySelector(`.${className}`);
    hiddenViewEl.classList.add('hidden_view')
}