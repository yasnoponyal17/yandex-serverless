import io
from flask import Flask, request, jsonify, render_template, send_file, redirect, url_for
from PIL import Image, ImageDraw, ImageFont

app = Flask(__name__)

storage = {}

@app.route('/')
def hello_world():
    return 'hello'

@app.route('/login', methods=['GET'])
def login():
    return jsonify({"author": "1155290"})

@app.route('/makeimage', methods=['GET', 'POST'])
def makeimage():
    if request.method == 'POST':
        width_raw = request.form.get('width')
        height_raw = request.form.get('height')
        text = request.form.get('text', '')

        try:
            width = int(width_raw)
            height = int(height_raw)
            if width <= 0 or height <= 0 or width > 2000 or height > 2000:
                raise ValueError()
        except (ValueError, TypeError):
            return render_template('makeimage.html', message='Invalid image size')

        img = Image.new('RGB', (width, height), color='lightgray')
        draw = ImageDraw.Draw(img)
        font = ImageFont.load_default(24)
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (width - text_width) // 2
        y = (height - text_height) // 2
        draw.text((x, y), text, font=font, fill='black')
        file_object = io.BytesIO()
        img.save(file_object, 'JPEG')
        file_object.seek(0)
        auto_filename = f"generated_{len(storage) + 1}.jpg"
        storage[auto_filename] = file_object.getvalue()
        file_object.seek(0)
        
        return send_file(file_object, mimetype='image/jpeg')

    return render_template('makeimage.html')

@app.route('/load_image', methods=['GET', 'POST'])
def load_image():
    if request.method == 'POST':
        file = request.files.get('image_file')
        custom_name = request.form.get('image_name', '').strip()
        
        if not file or file.filename == '':
            return "Файл не выбран", 400
            
        if not custom_name:
            custom_name = file.filename
            
        if not custom_name.lower().endswith(('.jpg', '.jpeg', '.png')):
            custom_name += '.jpg'
            
        if custom_name in storage:
            return render_template('load_image.html', error_message=f"Ошибка: Имя '{custom_name}' уже занято!")
            
        storage[custom_name] = file.read()
        
        return redirect(url_for('show_images'))
        
    return render_template('load_image.html')

@app.route('/images', methods=['GET'])
def show_images():
    return render_template('images.html', images=storage.keys())

@app.route('/storage/<filename>')
def get_stored_file(filename):
    if filename in storage:
        return send_file(io.BytesIO(storage[filename]), mimetype='image/jpeg')
    return "File Not Found", 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)