import os
import shutil
import subprocess
from typing import Dict, List, Any, Optional
from flask import Flask, jsonify, request, Response
from models import init_db, db, Dog, Breed

# Get the server directory path
base_dir: str = os.path.abspath(os.path.dirname(__file__))

app: Flask = Flask(__name__)
db_path: str = os.environ.get('DATABASE_PATH', os.path.join(base_dir, 'dogshelter.db'))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize the database with the app
init_db(app)

@app.after_request
def add_local_ui_headers(response: Response) -> Response:
    origin = request.headers.get('Origin')
    if origin in ('http://localhost:4321', 'http://127.0.0.1:4321'):
        response.headers['Access-Control-Allow-Origin'] = origin
        response.headers['Vary'] = 'Origin'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
        response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    return response

@app.route('/api/dogs', methods=['GET'])
def get_dogs() -> Response:
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 6, type=int)
    page = max(1, page)
    per_page = max(1, min(per_page, 100))

    query = db.session.query(
        Dog.id, 
        Dog.name, 
        Breed.name.label('breed')
    ).join(Breed, Dog.breed_id == Breed.id)
    
    total = query.count()
    dogs_query = query.offset((page - 1) * per_page).limit(per_page).all()
    
    dogs_list: List[Dict[str, Any]] = [
        {
            'id': dog.id,
            'name': dog.name,
            'breed': dog.breed
        }
        for dog in dogs_query
    ]
    
    return jsonify({
        'dogs': dogs_list,
        'page': page,
        'per_page': per_page,
        'total': total,
        'total_pages': max(1, -(-total // per_page))
    })

@app.route('/api/dogs/<int:id>', methods=['GET'])
def get_dog(id: int) -> tuple[Response, int] | Response:
    # Query the specific dog by ID and join with breed to get breed name
    dog_query = db.session.query(
        Dog.id,
        Dog.name,
        Breed.name.label('breed'),
        Dog.age,
        Dog.description,
        Dog.gender,
        Dog.status
    ).join(Breed, Dog.breed_id == Breed.id).filter(Dog.id == id).first()
    
    # Return 404 if dog not found
    if not dog_query:
        return jsonify({"error": "Dog not found"}), 404
    
    # Convert the result to a dictionary
    dog: Dict[str, Any] = {
        'id': dog_query.id,
        'name': dog_query.name,
        'breed': dog_query.breed,
        'age': dog_query.age,
        'description': dog_query.description,
        'gender': dog_query.gender,
        'status': dog_query.status.name
    }
    
    return jsonify(dog)

@app.route('/api/ultron/status', methods=['GET'])
def get_ultron_status() -> Response:
    return jsonify({
        'name': 'Ultron',
        'mode': 'browser-control',
        'operating_system': 'linux',
        'available_actions': ['open_browser', 'open_terminal', 'open_files', 'system_status']
    })

@app.route('/api/ultron/action', methods=['POST'])
def run_ultron_action() -> tuple[Response, int] | Response:
    payload = request.get_json(silent=True) or {}
    action = payload.get('action')

    if action == 'open_browser':
        url = str(payload.get('url', 'https://github.com')).strip()
        if not (url.startswith('https://') or url.startswith('http://')):
            return jsonify({'error': 'Only HTTP and HTTPS URLs are allowed'}), 400
        launcher = shutil.which('xdg-open')
        if not launcher:
            return jsonify({'error': 'No supported browser launcher was found'}), 503
        subprocess.Popen([launcher, url])
        return jsonify({'ok': True, 'message': f'Opened {url}'})

    if action == 'open_terminal':
        launcher = shutil.which('x-terminal-emulator')
        if not launcher:
            return jsonify({'error': 'No supported terminal emulator was found'}), 503
        subprocess.Popen([launcher])
        return jsonify({'ok': True, 'message': 'Opened terminal'})

    if action == 'open_files':
        launcher = shutil.which('xdg-open')
        if not launcher:
            return jsonify({'error': 'No supported file manager was found'}), 503
        subprocess.Popen([launcher, os.path.expanduser('~')])
        return jsonify({'ok': True, 'message': 'Opened file manager'})

    if action == 'system_status':
        uname = subprocess.run(['uname', '-nrs'], capture_output=True, text=True, check=False)
        uptime = subprocess.run(['uptime', '-p'], capture_output=True, text=True, check=False)
        return jsonify({
            'ok': True,
            'system': uname.stdout.strip() or 'Unknown',
            'uptime': uptime.stdout.strip() or 'Unknown'
        })

    return jsonify({'error': 'Unknown or unsupported action'}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5100) # Port 5100 to avoid macOS conflicts
