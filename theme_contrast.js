function getAverageColor(imgEl, callback) {
    const canvas = document.createElement("canvas");
    const ctx = canvas.getContext("2d");
    canvas.width = imgEl.naturalWidth;
    canvas.height = imgEl.naturalHeight;
    ctx.drawImage(imgEl, 0, 0);

    const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
    let r = 0, g = 0, b = 0;
    const length = imageData.data.length / 4;

    for (let i = 0; i < imageData.data.length; i += 4) {
        r += imageData.data[i];
        g += imageData.data[i + 1];
        b += imageData.data[i + 2];
    }
    r = Math.floor(r / length);
    g = Math.floor(g / length);
    b = Math.floor(b / length);

    const brightness = (r * 299 + g * 587 + b * 114) / 1000;

    callback(brightness < 128 ? "dark" : "light");
}

window.addEventListener("load", () => {
    const bgImg = document.querySelector(".hero img, .event-banner img");

    if (bgImg) {
        getAverageColor(bgImg, (mode) => {
            document.body.classList.remove("ui-on-dark", "ui-on-light");
            document.body.classList.add(mode === "dark" ? "ui-on-dark" : "ui-on-light");
        });
    } else {
        const bg = window.getComputedStyle(document.body).backgroundColor;
        const rgb = bg.match(/\d+/g).map(Number);
        const brightness = (rgb[0] * 299 + rgb[1] * 587 + rgb[2] * 114) / 1000;
        document.body.classList.add(brightness < 128 ? "ui-on-dark" : "ui-on-light");
    }
});
