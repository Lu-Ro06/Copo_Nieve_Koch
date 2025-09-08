from flask import Flask, send_file, request, render_template
from PIL import Image, ImageDraw
import io
import math

app = Flask(__name__)

# Constantes
IMAGE_SIZE = (800, 800)
BACKGROUND_COLOR = "#0f172a"
LINE_COLOR = "white"
PEN_WIDTH = 2

def draw_koch_segment(draw, order, size, start_pos, angle):
    if order == 0:
        end_x = start_pos[0] + size * math.cos(math.radians(angle))
        end_y = start_pos[1] + size * math.sin(math.radians(angle))
        end_pos = (end_x, end_y)
        draw.line([start_pos, end_pos], fill=LINE_COLOR, width=PEN_WIDTH)
        return end_pos, angle
    else:
        size /= 3.0
        pos1, angle = draw_koch_segment(draw, order - 1, size, start_pos, angle)
        pos2, angle = draw_koch_segment(draw, order - 1, size, pos1, angle + 60)
        pos3, angle = draw_koch_segment(draw, order - 1, size, pos2, angle - 120)
        final_pos, final_angle = draw_koch_segment(draw, order - 1, size, pos3, angle + 60)
        return final_pos, final_angle

def draw_full_snowflake(draw, order, size, start_pos):
    pos = start_pos
    angle = 0
    for _ in range(3):
        pos, angle = draw_koch_segment(draw, order, size, pos, angle)
        angle -= 120

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/snowflake", methods=["GET"])
def get_snowflake():
    order_str = request.args.get("order", "4")
    snowflake_type = request.args.get("type", "half")

    try:
        order = int(order_str)
        if not (0 <= order <= 6):
            return {"error": "El 'orden' debe ser entre 0 y 6."}, 400
    except ValueError:
        return {"error": "El 'orden' debe ser un número entero válido."}, 400

    # Crear imagen completa
    image = Image.new("RGB", IMAGE_SIZE, BACKGROUND_COLOR)
    draw = ImageDraw.Draw(image)
    size = 500

    h = size * math.sqrt(3) / 2
    start_x = (IMAGE_SIZE[0] - size) / 2
    start_y = (IMAGE_SIZE[1] - h) / 2 + h * 2/3
    start_pos = (start_x, start_y)

    # Dibujar copo completo
    draw_full_snowflake(draw, order, size, start_pos)

    if snowflake_type == "half":
        # "Tapar" la mitad derecha con el color de fondo
        width, height = image.size
        draw.rectangle([width // 2, 0, width, height], fill=BACKGROUND_COLOR)

    # Guardar en buffer
    img_buffer = io.BytesIO()
    image.save(img_buffer, format="PNG")
    img_buffer.seek(0)
    return send_file(img_buffer, mimetype="image/png")

if __name__ == "__main__":
    app.run(debug=True)
