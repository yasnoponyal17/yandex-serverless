# Лабораторная работа 12. Облачные приложения - Yandex.Serverless Applications
## Постановка задачи
На основе опыта работы с библиотекой Pillow создайте веб-приложение и разверните его в
Yandex Serverless Containers.

Приложение должно поддерживать следующие маршруты:

Маршрут /login
- Метод: GET
- Ответ: JSON {"author": "ваш_логин_в_moodle"}

Маршрут /makeimage (основная логика)
⎯ Поддерживает два метода:
▪ GET – возвращает HTML-страницу с формой (поля: width, height, text).
▪ POST – принимает данные из формы, генерирует изображение и
возвращает его как готовый JPG-файл (Content-Type: image/jpeg).
⎯ Параметры (из form-data или x-www-form-urlencoded):
▪ width – целое число, пиксели (допустимый диапазон, например, 10–2000)
▪ height – целое число, пиксели
▪ text – строка (будет нарисована на изображении, шрифт по умолчанию)
⎯ Валидация:
▪ Если width или height не являются положительными целыми числами (или
выходят за разумные пределы) – вернуть ту же страницу с формой и показать
сообщение: message: "Invalid image size"
⎯ При успехе:
▪ Создаётся изображение заданного размера, заливается цветом (например,
светло-серым), на нём рисуется переданный text (по центру).
▪ Возвращается HTTP-ответ с заголовком Content-Type: image/jpeg и
бинарными данными JPEG.
▪ Никакого base64, никакой отдельной страницы – браузер сам покажет
картинку или встроит её как обычное изображение.

Страница с формой (GET /makeimage) должна:
⎯ Содержать form с method="POST" и enctype="application/x-www-form-urlencoded".
⎯ Иметь поля width, height, text и кнопку отправки.
⎯ При наличии сообщения об ошибке (из предыдущего POST) – отображать его
красным цветом.

Маршрут «/load_image»
Поддерживает 2 метода. Метод POST и GET.
Веб-страница для загрузки изображения:
- Метод GET
- Ответ: Веб-страница с формой для загрузки изображения (поля: название
изображения (если поле пустое должно быть автозаполнение после выбора), кнопка
для выбора изображения).
- Если указанное имя изображения уже занято выводить сообщение об ошибке и
отменять загрузку.
Прием и загрузка происходит по этому же пути, только через метод POST.

Маршрут «/images»
- Метод GET
- Ответ: Веб-страница с выводом плиткой всех ранее созданных и загруженных
изображений

## Структура проекта
```bash
yandex-serverless/
├── app.py
├── Dockerfile
└── templates/
    ├── makeimage.html
    ├── load_image.html
    └── images.html
```

## Код app.py
```python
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
```

## Dockerfile
```dockerfile
FROM python:3.10-slim

WORKDIR /app

RUN pip install --no-cache-dir Flask Pillow

COPY app.py .
COPY templates/ ./templates/

EXPOSE 8080

CMD ["python", "app.py"]
```

## Результат работы
Воспользовавшись пошаговой инструкцией из файлов к лабораторной работе развернул деплой на Yandex Cloud.
### Container Registry
![container registry](images/container-registry.png)
### Serverless Container
![serverless container](images/serverless-container.png)
### Начальная страница
![start page](images/start.png)
### Страница makeimage
![makeimage](images/makeimage.png)
### Страница load_image
![load_image](images/load_image.png)
### Страница images
![images](images/images.png)
