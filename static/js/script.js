
// =========================================
// 1. MOBILE NAVIGATION
// =========================================

const menuToggle = document.getElementById("menuToggle");
const navLinks = document.getElementById("navLinks");

if (menuToggle && navLinks) {

    menuToggle.addEventListener("click", () => {

        const isOpen = navLinks.classList.toggle("open");

        menuToggle.setAttribute("aria-expanded", isOpen);

        menuToggle.textContent = isOpen ? "✕" : "☰";

    });

    navLinks.querySelectorAll("a").forEach(link => {

        link.addEventListener("click", () => {

            navLinks.classList.remove("open");

            menuToggle.setAttribute("aria-expanded", "false");

            menuToggle.textContent = "☰";

        });

    });

}


// =========================================
// 2. TYPING ANIMATION
// =========================================

const typingText = document.getElementById("typingText");

if (typingText) {

    const words = [
        "Aspiring Developer",
        "Python Programmer",
        "Tech Enthusiast",
        "Creative Thinker"
    ];

    let wordIndex = 0;
    let charIndex = 0;
    let deleting = false;

    function typeEffect() {

        const currentWord = words[wordIndex];

        if (deleting) {

            charIndex--;

        } else {

            charIndex++;

        }

        typingText.textContent = currentWord.substring(0, charIndex);

        let speed = deleting ? 45 : 90;

        if (!deleting && charIndex === currentWord.length) {

            deleting = true;
            speed = 1400;

        } else if (deleting && charIndex === 0) {

            deleting = false;
            wordIndex = (wordIndex + 1) % words.length;
            speed = 350;

        }

        setTimeout(typeEffect, speed);

    }

    typeEffect();

}


// =========================================
// 3. SCROLL REVEAL ANIMATIONS
// =========================================

const revealElements = document.querySelectorAll(".reveal");

const observer = new IntersectionObserver((entries, observerInstance) => {

    entries.forEach(entry => {

        if (entry.isIntersecting) {

            entry.target.classList.add("visible");

            observerInstance.unobserve(entry.target);

        }

    });

}, {
    threshold: 0.12
});

revealElements.forEach(element => {

    observer.observe(element);

});


// =========================================
// 4. ACTIVE NAVIGATION LINK
// =========================================

const sections = document.querySelectorAll("main section[id]");
const navigationLinks = document.querySelectorAll(".nav-links a");

function updateActiveLink() {

    let currentSection = "";

    sections.forEach(section => {

        const sectionTop = section.offsetTop - 150;

        if (window.scrollY >= sectionTop) {

            currentSection = section.getAttribute("id");

        }

    });

    navigationLinks.forEach(link => {

        link.classList.remove("active");

        if (link.getAttribute("href") === `#${currentSection}`) {

            link.classList.add("active");

        }

    });

}

window.addEventListener("scroll", updateActiveLink);

updateActiveLink();


// =========================================
// 5. CURRENT YEAR
// =========================================

const currentYear = document.getElementById("currentYear");

if (currentYear) {

    currentYear.textContent = new Date().getFullYear();

}


// =========================================
// 6. CONTACT FORM SUBMIT FEEDBACK
// =========================================

const contactForm = document.querySelector(".contact-form");

if (contactForm) {

    contactForm.addEventListener("submit", () => {

        const submitButton = contactForm.querySelector(
            'button[type="submit"]'
        );

        if (submitButton && contactForm.checkValidity()) {

            submitButton.disabled = true;

            submitButton.textContent = "Sending...";

        }

    });

}


// =========================================
// 7. FLASH MESSAGE AUTO DISMISS
// =========================================

const flashContainer = document.getElementById("flashContainer");

if (flashContainer) {

    setTimeout(() => {

        flashContainer.style.transition = "opacity 0.5s ease";

        flashContainer.style.opacity = "0";

        setTimeout(() => {

            flashContainer.remove();

        }, 500);

    }, 7000);

}
