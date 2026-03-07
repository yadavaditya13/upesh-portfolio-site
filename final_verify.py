from app import app
from utils import load_data

with app.app_context():
    data = load_data()
    print("--- Verification Check ---")
    print(f"Hero Title: {data['hero']['title']}")
    print(f"About Desc (First 50 chars): {data['about']['description'][:50]}...")
    print(f"Resume Link: {data['hero']['cta_link']}")
    print(f"Profile Pic: {data['about']['image']}")
    print(f"Languages Count: {len(data.get('languages', {}).get('items', []))}")
    print(f"Certifications Count: {len(data.get('certifications', {}).get('items', []))}")
    print(f"Projects Count on Landing: {len(data.get('projects', {}).get('items', []))}")
    print(f"Blog Count on Landing: {len(data.get('blog', {}).get('items', []))}")
    print("--------------------------")

client = app.test_client()
response = client.get('/')
print(f"Landing Page Status: {response.status_code}")
content = response.data.decode()
print(f"Blog Button in Nav: {'#blog' in content}")
print(f"View All Projects Link: {'/projects' in content}")
print(f"View More Blogs Link: {'/insights' in content}")
print(f"Languages Section Present: {'Languages' in content}")
print(f"Certifications Section Present: {'Certifications' in content}")
