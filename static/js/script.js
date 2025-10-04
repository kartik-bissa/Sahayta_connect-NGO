document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('donationForm');
    const messageDisplay = document.getElementById('formMessage');

    if (form) {
        form.addEventListener('submit', function(event) {
            
            // Clear previous messages
            messageDisplay.textContent = "";

            const name = document.getElementById('name').value.trim();
            const email = document.getElementById('email').value.trim();
            const amountInput = document.getElementById('amount');
            const amount = parseFloat(amountInput.value);
            
            let isValid = true;

            // 1. Check for empty fields
            if (name === "" || email === "" || amountInput.value.trim() === "") {
                messageDisplay.textContent = "Please fill in all required fields.";
                isValid = false;
            }

            // 2. Check for minimum amount
            if (isValid && (isNaN(amount) || amount < 5.00)) {
                messageDisplay.textContent = "A minimum donation of $5.00 is required.";
                isValid = false;
            }
            
            // 3. Simple email format check
            if (isValid) {
                const emailPattern = /^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,6}$/;
                if (!emailPattern.test(email)) {
                    messageDisplay.textContent = "Please enter a valid email address.";
                    isValid = false;
                }
            }

            if (!isValid) {
                event.preventDefault(); // Stop the form submission
            }
            
            // Note: Final security and data validation is done on the Python backend (app.py).
        });
    }
});
