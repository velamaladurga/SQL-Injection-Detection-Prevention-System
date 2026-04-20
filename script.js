console.log("SQL Injection Detection System Loaded Successfully");

window.addEventListener("load", () => {
    console.log("Page fully loaded");
});

document.addEventListener("DOMContentLoaded", () => {
    const buttons = document.querySelectorAll(".btn, button");

    buttons.forEach(button => {
        button.addEventListener("mouseenter", () => {
            button.style.transform = "scale(1.03)";
        });

        button.addEventListener("mouseleave", () => {
            button.style.transform = "scale(1)";
        });
    });
});