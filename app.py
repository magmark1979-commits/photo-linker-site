import os
from flask import Flask, request, redirect, url_for, send_from_directory, render_template_string
from werkzeug.utils import secure_filename

# На хостинге папка 'uploads' будет использоваться только для маршрутизации,
# но файлы физически сохраняться туда не будут, так как хостинг часто стирает временные данные.
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

app = Flask(__name__)
# Установите путь для конфигурации
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Убираем проверку на создание локальной папки "uploads", так как на хостинге это не нужно.
# if not os.path.exists(UPLOAD_FOLDER):
#     os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- Фронтенд: HTML-шаблон для загрузки ---
HTML_FORM = """
<!doctype html>
<title>Фото в Ссылку</title>
<style>
    body { font-family: sans-serif; text-align: center; }
    form { margin-bottom: 20px; padding: 20px; border: 1px solid #ccc; display: inline-block; }
    h2 { color: green; }
    .image-container { margin-top: 20px; }
</style>
<h1>Загрузите вашу фотографию</h1>
<form method=post action="/upload" enctype=multipart/form-data>
  <input type=file name=file required>
  <input type=submit value="Загрузить">
</form>

{% if link %}
  <h2>Ваша ссылка готова!</h2>
  <p>Скопируйте и поделитесь:</p>
  <p><a href="{{ link }}">{{ link }}</a></p>
  <div class="image-container">
    <img src="{{ link }}" style="max-width: 100%; height: auto; border: 1px solid #eee;">
  </div>
{% endif %}
"""

@app.route('/', methods=['GET'])
def index():
    return render_template_string(HTML_FORM, link=None)

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return redirect(url_for('index'))
    file = request.files['file']
    
    if file.filename == '':
        return redirect(url_for('index'))
        
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        
        # ВНИМАНИЕ: Здесь мы сохраняем файл временно на хостинге.
        # Это не надежно для долгосрочного хранения!
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # --- ВАЖНОЕ ИЗМЕНЕНИЕ ---
        # На хостинге нам нужен существующий путь для сохранения, 
        # поэтому временно создадим директорию, если ее нет
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        # ------------------------
        
        file.save(file_path)
        
        file_url = url_for('uploaded_file', filename=filename, _external=True)
        
        return render_template_string(HTML_FORM, link=file_url)

    return 'Ошибка: Недопустимый формат файла.', 400

# --- Роут для просмотра изображения по ссылке ---
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    # Эта функция ищет и отдает файл из папки UPLOAD_FOLDER
    # На хостинге это будет временное хранилище.
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


if __name__ == '__main__':
    # Эта команда запускается только локально. На хостинге используется Procfile.
    app.run(debug=True)