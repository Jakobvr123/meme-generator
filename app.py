import os
import io
import base64
import socket
from flask import Flask, render_template, request
from PIL import Image, ImageDraw, ImageFont

app = Flask(__name__)

def add_meme_text(image, top_text, bottom_text):
    img = image.convert("RGB")
    draw = ImageDraw.Draw(img)
    width, height = img.size

    font_size = max(20, int(height * 0.08))
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    try:
        font = ImageFont.truetype(font_path, font_size)
    except IOError:
        font = ImageFont.load_default()

    def draw_text_with_outline(text, y_pos):
        if not text:
            return
        text = text.upper()
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        x_pos = (width - text_width) / 2
        outline_range = max(2, int(font_size * 0.06))

        for dx in range(-outline_range, outline_range + 1):
            for dy in range(-outline_range, outline_range + 1):
                draw.text((x_pos + dx, y_pos + dy), text, font=font, fill="black")
        draw.text((x_pos, y_pos), text, font=font, fill="white")

    draw_text_with_outline(top_text, height * 0.04)

    if bottom_text:
        bbox = draw.textbbox((0, 0), bottom_text.upper(), font=font)
        text_height = bbox[3] - bbox[1]
        draw_text_with_outline(bottom_text, height - text_height - (height * 0.06))

    return img

@app.route("/", methods=["GET", "POST"])
def index():
    meme_data = None
    container_id = socket.gethostname()

    if request.method == "POST":
        file = request.files.get("image")
        top_text = request.form.get("top_text", "")
        bottom_text = request.form.get("bottom_text", "")

        if file and file.filename:
            img = Image.open(file.stream)
            meme_img = add_meme_text(img, top_text, bottom_text)

            buf = io.BytesIO()
            meme_img.save(buf, format="PNG")
            meme_data = base64.b64encode(buf.getvalue()).decode("utf-8")

    return render_template("index.html", meme_data=meme_data, container_id=container_id)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)