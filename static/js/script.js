document.addEventListener("DOMContentLoaded", () => {
    const blocks = document.querySelectorAll(".block");
    blocks.forEach(block => {
        block.addEventListener("click", () => {
            const blockId = block.getAttribute("data-id");
            window.location.href = `/block/${blockId}`;
        });
    });

    const modeButtons = document.querySelectorAll(".mode-btn");
    modeButtons.forEach(button => {
        button.addEventListener("click", () => {
            modeButtons.forEach(btn => btn.classList.remove("active"));
            button.classList.add("active");
        });
    });
});
