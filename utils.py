import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, 'data.json')

from models import Hero, About, Contact, Skill, Project, Experience, Education, Testimonial, BlogPost, SectionConfig, CustomField, Approach, ApproachPoint, Language, Certification

def load_data():
    """Loads data from the database and returns it in the old dictionary format."""
    data = {}
    
    # 1. SectionConfigs
    configs = SectionConfig.query.all()
    for config in configs:
        data[config.id] = {
            'title': config.title,
            'visible': config.visible,
            'order': config.order,
            'items': [] # Default for list sections
        }
    
    # Ensure standard sections exist even if not in DB SectionConfig yet
    standard_sections = ['hero', 'about', 'contact', 'skills', 'projects', 'experience', 'education', 'testimonials', 'blog', 'approach', 'languages', 'certifications']
    for section in standard_sections:
        if section not in data:
            data[section] = {
                'title': section.replace('_', ' ').title(),
                'visible': True,
                'order': 99,
                'items': []
            }
    
    # Merge Custom Fields (Section Level)
    custom_fields = CustomField.query.all()
    for cf in custom_fields:
        if cf.section_id not in data:
            data[cf.section_id] = {'title': cf.section_id.title(), 'visible': True, 'order': 99}
        data[cf.section_id][cf.key] = cf.value

    # Singleton Models Loading
    hero = Hero.query.first()
    if hero:
        data.setdefault('hero', {}).update({
            'title': hero.title,
            'subtitle': hero.subtitle,
            'description': hero.description,
            'cta_text': hero.cta_text,
            'cta_link': hero.cta_link
        })
    
    about = About.query.first()
    if about:
        data.setdefault('about', {}).update({
            'title': about.title,
            'description': about.description,
            'image': about.image
        })

    contact = Contact.query.first()
    if contact:
        data.setdefault('contact', {}).update({
            'title': contact.title,
            'email1': contact.email1,
            'phone1': contact.phone1,
            'address1': contact.address1,
            'city': contact.city,
            'zipcode': contact.zipcode,
            'country': contact.country,
            'email2': contact.email2,
            'phone2': contact.phone2,
            'address2': contact.address2,
            'linkedin': contact.linkedin
        })

    # Helper to merge extra_data
    def get_item_data(item_obj, fields):
        res = {f: getattr(item_obj, f) for f in fields}
        if hasattr(item_obj, 'extra_data') and item_obj.extra_data:
            try:
                extra = json.loads(item_obj.extra_data)
                res.update(extra)
            except:
                pass
        return res

    # 5. List items
    if 'skills' in data:
        data['skills']['items'] = [get_item_data(s, ['name', 'level', 'category']) for s in Skill.query.all()]
    if 'projects' in data:
        data['projects']['items'] = [get_item_data(p, ['title', 'description', 'content', 'image', 'link', 'category']) for p in Project.query.all()]
    if 'experience' in data:
        data['experience']['items'] = [get_item_data(e, ['role', 'company', 'duration', 'description', 'category']) for e in Experience.query.all()]
    if 'education' in data:
        data['education']['items'] = [get_item_data(e, ['degree', 'school', 'year']) for e in Education.query.all()]
    if 'testimonials' in data:
        data['testimonials']['items'] = [get_item_data(t, ['name', 'company', 'feedback']) for t in Testimonial.query.all()]
    if 'blog' in data:
        data['blog']['items'] = [get_item_data(b, ['title', 'date', 'excerpt', 'content']) for b in BlogPost.query.all()]
    if 'languages' in data:
        data['languages']['items'] = [get_item_data(l, ['name', 'level']) for l in Language.query.all()]
    if 'certifications' in data:
        data['certifications']['items'] = [get_item_data(c, ['name', 'description']) for c in Certification.query.all()]

    # 6. Approach
    approach = Approach.query.first()
    if approach:
        data.setdefault('approach', {}).update({
            'title': approach.title,
            'description': approach.description,
            'points': []
        })
        points = ApproachPoint.query.all()
        for p in points:
            p_data = {'content': p.content}
            if p.extra_data:
                try:
                    p_data.update(json.loads(p.extra_data))
                except:
                    pass
            data['approach']['points'].append(p_data)
        # If points are handled as 'items' for admin compatibility:
        data['approach']['items'] = data['approach']['points']

    return data

def save_data(data):
    """Placeholder for saving data. In DB mode, logic is moved to specific update routes."""
    # Since existing app.py calls save_data(data) after updating the DICT, 
    # we need this to persist changes to the DB for compatibility.
    # However, many routes in app.py now use the API which we will update.
    return True
def migrate_json_to_db(json_data, db, models):
    """Seeds the database from JSON data if DB is empty."""
    if not json_data:
        return

    # Helper to avoid duplicates or re-migrating
    if models.SectionConfig.query.first():
        return

    # 1. SectionConfigs & Standard Sections
    standard_sections = ['hero', 'about', 'contact', 'skills', 'projects', 'experience', 'education', 'testimonials', 'blog', 'approach', 'languages', 'certifications']
    
    for key, section_data in json_data.items():
        # Create SectionConfig
        config = models.SectionConfig(
            id=key,
            title=section_data.get('title', key.title()) if isinstance(section_data, dict) else key.title(),
            visible=section_data.get('visible', True) if isinstance(section_data, dict) else True,
            order=section_data.get('order', 0) if isinstance(section_data, dict) else 0
        )
        db.session.add(config)

        # Handle Custom Fields for ANY section
        if isinstance(section_data, dict):
            for field_key, field_val in section_data.items():
                if field_key not in ['items', 'title', 'visible', 'order', 'id']:
                    # Check if it fits in a singleton model
                    is_singleton = False
                    if key == 'hero' and hasattr(models.Hero, field_key): is_singleton = True
                    elif key == 'about' and hasattr(models.About, field_key): is_singleton = True
                    elif key == 'contact' and hasattr(models.Contact, field_key): is_singleton = True
                    
                    if not is_singleton:
                        # Save as CustomField
                        cf = models.CustomField(section_id=key, key=field_key, value=str(field_val))
                        db.session.add(cf)

    # 2. Hero
    hero_data = json_data.get('hero', {})
    if hero_data:
        db.session.add(models.Hero(
            title=hero_data.get('title'),
            subtitle=hero_data.get('subtitle'),
            description=hero_data.get('description'),
            cta_text=hero_data.get('cta_text'),
            cta_link=hero_data.get('cta_link')
        ))

    # 3. About
    about_data = json_data.get('about', {})
    if about_data:
        db.session.add(models.About(
            title=about_data.get('title'),
            description=about_data.get('description'),
            image=about_data.get('image')
        ))

    # 4. Contact
    contact_data = json_data.get('contact', {})
    if contact_data:
        db.session.add(models.Contact(
            title=contact_data.get('title'),
            email1=contact_data.get('email1'),
            phone1=contact_data.get('phone1'),
            address1=contact_data.get('address1'),
            city=contact_data.get('city'),
            zipcode=contact_data.get('zipcode'),
            country=contact_data.get('country'),
            email2=contact_data.get('email2'),
            phone2=contact_data.get('phone2'),
            address2=contact_data.get('address2'),
            linkedin=contact_data.get('linkedin')
        ))

    # Migrating Approach Point items
    approach_data = json_data.get('approach', {})
    if approach_data:
        db.session.add(models.Approach(
            title=approach_data.get('title'),
            description=approach_data.get('description')
        ))
        # Support both 'points' and 'items' for migration
        pts = approach_data.get('points', []) or approach_data.get('items', [])
        for pt in pts:
            if isinstance(pt, str):
                db.session.add(models.ApproachPoint(content=pt))
            elif isinstance(pt, dict):
                content = pt.pop('content', '')
                db.session.add(models.ApproachPoint(content=content, extra_data=json.dumps(pt) if pt else None))

    # Helper to migrate items with extra data
    def add_item_with_extra(model_class, item_data, standard_fields):
        main_data = {}
        extra_data = {}
        for k, v in item_data.items():
            if k in standard_fields:
                main_data[k] = v
            else:
                extra_data[k] = v
        
        obj = model_class(**main_data)
        if extra_data:
            obj.extra_data = json.dumps(extra_data)
        db.session.add(obj)

    # 5. List items
    for item in json_data.get('skills', {}).get('items', []):
        add_item_with_extra(models.Skill, item, ['name', 'level', 'category'])
    
    for item in json_data.get('projects', {}).get('items', []):
        add_item_with_extra(models.Project, item, ['title', 'description', 'content', 'image', 'link', 'category'])

    for item in json_data.get('experience', {}).get('items', []):
        add_item_with_extra(models.Experience, item, ['role', 'company', 'duration', 'description', 'category'])

    for item in json_data.get('education', {}).get('items', []):
        add_item_with_extra(models.Education, item, ['degree', 'school', 'year'])

    for item in json_data.get('testimonials', {}).get('items', []):
        add_item_with_extra(models.Testimonial, item, ['name', 'company', 'feedback'])

    for item in json_data.get('blog', {}).get('items', []):
        add_item_with_extra(models.BlogPost, item, ['title', 'date', 'excerpt', 'content'])
    
    for item in json_data.get('languages', {}).get('items', []):
        add_item_with_extra(models.Language, item, ['name', 'level'])
    
    for item in json_data.get('certifications', {}).get('items', []):
        add_item_with_extra(models.Certification, item, ['name', 'description'])

    db.session.commit()
