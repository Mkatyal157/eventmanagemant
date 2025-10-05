document.addEventListener("DOMContentLoaded", () => {
  const toggleBtn = document.getElementById("toggleTheme");

  // Load saved theme
  const savedTheme = localStorage.getItem("theme");
  if (savedTheme) document.body.classList.add(savedTheme);

  toggleBtn.addEventListener("click", () => {
    if (document.body.classList.contains("light-theme")) {
      // Switch to party mode
      document.body.classList.remove("light-theme");
      document.body.classList.add("party-mode");
      localStorage.setItem("theme", "party-mode");

      // Optional confetti effect 🎉
      for (let i = 0; i < 3; i++) {
        setTimeout(() => {
          confetti();
        }, i * 1000);
      }

    } else if (document.body.classList.contains("party-mode")) {
      // Switch back to dark
      document.body.classList.remove("party-mode");
      localStorage.setItem("theme", "dark");

    } else {
      // Switch to light
      document.body.classList.add("light-theme");
      localStorage.setItem("theme", "light");
    }
  });
});

// ✅ Simple Confetti 🎉
function confetti() {
  const colors = ["#ff0", "#f0f", "#0ff", "#0f0", "#f00", "#00f"];
  const confettiEl = document.createElement("div");
  confettiEl.innerHTML = "🎉";
  confettiEl.style.position = "fixed";
  confettiEl.style.left = Math.random() * window.innerWidth + "px";
  confettiEl.style.top = "-20px";
  confettiEl.style.fontSize = "24px";
  confettiEl.style.color = colors[Math.floor(Math.random() * colors.length)];
  confettiEl.style.zIndex = "9999";
  document.body.appendChild(confettiEl);

  let fall = setInterval(() => {
    confettiEl.style.top = (parseInt(confettiEl.style.top) + 5) + "px";
    if (parseInt(confettiEl.style.top) > window.innerHeight) {
      clearInterval(fall);
      confettiEl.remove();
    }
  }, 50);
}
