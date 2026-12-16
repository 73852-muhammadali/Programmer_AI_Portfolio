
// Mobile Navigation

const navLinks = document.querySelectorAll(".nav-links a");

navLinks.forEach((link) => {

    link.addEventListener("click", () => {

        navLinks.forEach((item) => {
            item.classList.remove("active");
        });

        link.classList.add("active");

    });

});


// Smooth Scrolling

document.querySelectorAll('a[href^="#"]').forEach((link) => {

    link.addEventListener("click", function (event) {

        const target = document.querySelector(this.getAttribute("href"));

        if (target) {

            event.preventDefault();

            target.scrollIntoView({
                behavior: "smooth"
            });

        }

    });

});


// Reveal Sections on Scroll

const sections = document.querySelectorAll(".section, .hero");

const observer = new IntersectionObserver((entries) => {

    entries.forEach((entry) => {

        if (entry.isIntersecting) {

            entry.target.classList.add("visible");

        }

    });

}, {
    threshold: 0.1
});


sections.forEach((section) => {
    observer.observe(section);
});


// Footer Year

const footer = document.querySelector(".footer p");

if (footer) {

    footer.textContent =
        `© ${new Date().getFullYear()} Muhammad Ali. All Rights Reserved.`;

}


// CONTACT FORM BACKEND INTEGRATION

const contactForm = document.getElementById("contactForm");

const formStatus = document.getElementById("formStatus");

if (contactForm) {

    contactForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const formData = {

            name: document.getElementById("name").value.trim(),

            email: document.getElementById("email").value.trim(),

            message: document.getElementById("message").value.trim()

        };


        formStatus.textContent = "Sending your message...";


        try {

            const response = await fetch(
                "http://127.0.0.1:5000/api/contact",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify(formData)

                }
            );


            const result = await response.json();


            if (!response.ok) {

                throw new Error(
                    result.error || "Unable to send message."
                );

            }


            formStatus.textContent =
                "Message sent successfully! Thank you for contacting me.";

            contactForm.reset();


        } catch (error) {

            formStatus.textContent =
                "Message could not be sent. Please make sure the backend is running.";

            console.error("Contact Form Error:", error);

        }

    });

}


console.log("Portfolio website JavaScript loaded successfully!");
