import os
import json
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from models import db, Hero, About, Contact, Skill, Project, Experience, Education, Testimonial, BlogPost, SectionConfig
import models
from utils import load_data, save_data, migrate_json_to_db, DATA_FILE
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, 
            template_folder=os.path.join(BASE_DIR, 'templates'),
            static_folder=os.path.join(BASE_DIR, 'static'))
app.secret_key = 'super_secret_key_change_this_in_production'

# Database Configuration
# Use local sqlite if DATABASE_URL is not set (e.g., local development)
DB_URL = os.environ.get('DATABASE_URL')
if DB_URL and DB_URL.startswith("postgres://"):
    DB_URL = DB_URL.replace("postgres://", "postgresql://", 1)

app.config['SQLALCHEMY_DATABASE_URI'] = DB_URL or 'sqlite:///portfolio.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

with app.app_context():
    db.create_all()
    # Auto-migrate from JSON if DB is new
    if os.path.exists(DATA_FILE):
        import json
        try:
            with open(DATA_FILE, 'r') as f:
                json_data = json.load(f)
                migrate_json_to_db(json_data, db, models)
        except Exception as e:
            print(f"Migration error: {e}")

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Admin credentials for MVP
USERS = {
    'upeshyadav': 'Superuser@123'
}

@app.route('/')
def index():
    data = load_data()
    return render_template('index.html', data=data)

@app.route('/projects')
def all_projects():
    data = load_data()
    return render_template('all_projects.html', data=data)

@app.route('/insights')
def all_insights():
    data = load_data()
    return render_template('insights.html', data=data)

@app.route('/project/<int:project_id>')
def project_detail(project_id):
    data = load_data()
    projects = data.get('projects', {}).get('items', [])
    if 0 <= project_id < len(projects):
        return render_template('project_detail.html', project=projects[project_id], id=project_id)
    return redirect(url_for('index'))

@app.route('/insight/<int:insight_id>')
def insight_detail(insight_id):
    data = load_data()
    insights = data.get('blog', {}).get('items', [])
    if 0 <= insight_id < len(insights):
        return render_template('insight_detail.html', insight=insights[insight_id], id=insight_id)
    return redirect(url_for('index'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username in USERS and USERS[username] == password:
            session['logged_in'] = True
            return redirect(url_for('admin'))
        else:
            flash('Invalid credentials')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('index'))

@app.route('/admin')
def admin():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    data = load_data()
    return render_template('admin.html', data=data)

@app.route('/api/upload-profile-pic', methods=['POST'])
def upload_profile_pic():
    if not session.get('logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Update Database
        about = models.About.query.first()
        if not about:
            about = models.About()
            db.session.add(about)
        about.image = f'/static/uploads/{filename}'
        db.session.commit()
        
        return jsonify({'success': True, 'url': about.image})
    
    return jsonify({'error': 'File type not allowed'}), 400

@app.route('/api/upload-resume', methods=['POST'])
def upload_resume():
    if not session.get('logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Update Database
        hero = models.Hero.query.first()
        if not hero:
            hero = models.Hero()
            db.session.add(hero)
        hero.cta_link = f'/static/uploads/{filename}'
        db.session.commit()
        
        return jsonify({'success': True, 'url': hero.cta_link})
    
    return jsonify({'error': 'File type not allowed'}), 400

@app.route('/api/update-section/<section_id>', methods=['POST'])
def update_section(section_id):
    if not session.get('logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    new_content = request.json
    
    # 1. Handle List Items (Generic Logic)
    if 'items' in new_content:
        items_data = new_content['items']
        
        # Mapping section_id to model class and its standard fields
        model_mapping = {
            'skills': (models.Skill, ['name', 'level', 'category']),
            'projects': (models.Project, ['title', 'description', 'content', 'image', 'link', 'category']),
            'experience': (models.Experience, ['role', 'company', 'duration', 'description', 'category']),
            'education': (models.Education, ['degree', 'school', 'year']),
            'testimonials': (models.Testimonial, ['name', 'company', 'feedback']),
            'blog': (models.BlogPost, ['title', 'date', 'excerpt', 'content']),
            'approach': (models.ApproachPoint, ['content']),
            'languages': (models.Language, ['name', 'level']),
            'certifications': (models.Certification, ['name', 'description'])
        }
        
        if section_id in model_mapping:
            model_class, standard_fields = model_mapping[section_id]
            model_class.query.delete() # Simple overwrite for MVP
            
            for item in items_data:
                main_data = {}
                extra_data = {}
                for k, v in item.items():
                    if k in standard_fields:
                        main_data[k] = v
                    elif k not in ['id']: # Skip system fields
                        extra_data[k] = v
                
                obj = model_class(**main_data)
                if extra_data:
                    obj.extra_data = json.dumps(extra_data)
                db.session.add(obj)

    # 2. Handle Singleton Objects
    singleton_mapping = {
        'hero': models.Hero,
        'about': models.About,
        'contact': models.Contact,
        'approach': models.Approach
    }
    
    obj = None
    if section_id in singleton_mapping:
        model_class = singleton_mapping[section_id]
        obj = model_class.query.first()
        if not obj:
            obj = model_class()
            db.session.add(obj)

    # 3. Update Section Configuration
    config = models.SectionConfig.query.get(section_id)
    if not config:
        config = models.SectionConfig(id=section_id, title=section_id.title(), visible=True)
        db.session.add(config)
    
    if 'title' in new_content: config.title = new_content['title']
    if 'visible' in new_content: config.visible = new_content['visible']
    if 'order' in new_content: config.order = new_content['order']

    # 4. Update Singleton Fields and Section-Level Custom Fields
    if isinstance(new_content, dict):
        for key, value in new_content.items():
            if key in ['items', 'title', 'visible', 'order', 'id']:
                continue
                
            # If it's a field on the singleton object
            if obj and hasattr(obj, key):
                setattr(obj, key, value)
            else:
                # Store as a section-level CustomField
                cf = models.CustomField.query.filter_by(section_id=section_id, key=key).first()
                if not cf:
                    cf = models.CustomField(section_id=section_id, key=key)
                    db.session.add(cf)
                cf.value = str(value)
            
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/toggle-visibility/<section_id>', methods=['POST'])
def toggle_visibility(section_id):
    if not session.get('logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
        
    config = models.SectionConfig.query.get(section_id)
    if not config:
        return jsonify({'error': 'Section not found'}), 404
        
    config.visible = not config.visible
    db.session.commit()
    
    return jsonify({'success': True, 'visible': config.visible})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
