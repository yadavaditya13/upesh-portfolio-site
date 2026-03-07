from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class SectionConfig(db.Model):
    id = db.Column(db.String(50), primary_key=True)
    title = db.Column(db.String(200))
    visible = db.Column(db.Boolean, default=True)
    order = db.Column(db.Integer, default=0)

class CustomField(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    section_id = db.Column(db.String(50), index=True)
    key = db.Column(db.String(100))
    value = db.Column(db.Text)

class Hero(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    subtitle = db.Column(db.String(500))
    description = db.Column(db.Text)
    cta_text = db.Column(db.String(100))
    cta_link = db.Column(db.String(500))

class About(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    image = db.Column(db.String(500))

class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    email1 = db.Column(db.String(120))
    phone1 = db.Column(db.String(20))
    address1 = db.Column(db.String(200))
    city = db.Column(db.String(100))
    zipcode = db.Column(db.String(20))
    country = db.Column(db.String(100))
    email2 = db.Column(db.String(120))
    phone2 = db.Column(db.String(20))
    address2 = db.Column(db.String(200))
    linkedin = db.Column(db.String(500))

class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    level = db.Column(db.String(50))
    category = db.Column(db.String(100))
    extra_data = db.Column(db.Text) # Stores JSON string for flexible fields

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    description = db.Column(db.String(500))
    content = db.Column(db.Text)
    image = db.Column(db.String(500))
    link = db.Column(db.String(500))
    category = db.Column(db.String(100))
    extra_data = db.Column(db.Text)

class Experience(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(200))
    company = db.Column(db.String(200))
    duration = db.Column(db.String(100))
    description = db.Column(db.Text)
    category = db.Column(db.String(100))
    extra_data = db.Column(db.Text)

class Education(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    degree = db.Column(db.String(200))
    school = db.Column(db.String(200))
    year = db.Column(db.String(50))
    extra_data = db.Column(db.Text)

class Testimonial(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200))
    company = db.Column(db.String(200))
    feedback = db.Column(db.Text)
    extra_data = db.Column(db.Text)

class BlogPost(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    date = db.Column(db.String(50))
    excerpt = db.Column(db.String(500))
    content = db.Column(db.Text)
    extra_data = db.Column(db.Text)

class Approach(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    description = db.Column(db.Text)

class ApproachPoint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text)
    extra_data = db.Column(db.Text)

class Language(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    level = db.Column(db.String(100))
    extra_data = db.Column(db.Text)

class Certification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200))
    description = db.Column(db.Text)
    extra_data = db.Column(db.Text)
