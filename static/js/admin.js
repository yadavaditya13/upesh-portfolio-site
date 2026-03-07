function toggleSection(key) {
    const body = document.getElementById(`body-${key}`);
    const btn = document.querySelector(`#section-${key} .expand-btn i`);
    if (body.style.display === 'block') {
        body.style.display = 'none';
        btn.classList.remove('fa-chevron-up');
        btn.classList.add('fa-chevron-down');
    } else {
        body.style.display = 'block';
        btn.classList.remove('fa-chevron-down');
        btn.classList.add('fa-chevron-up');
    }
}

async function toggleVisibility(key) {
    try {
        const response = await fetch(`/api/toggle-visibility/${key}`, {
            method: 'POST'
        });
        const result = await response.json();
        if (result.success) {
            // Optional: show toast notification
        } else {
            alert('Failed to update visibility');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred');
    }
}

async function saveSection(event, key) {
    event.preventDefault();
    const form = event.target;
    const formData = new FormData(form);
    const data = {};
    const items = [];

    // Helper to set nested values
    for (let [name, value] of formData.entries()) {
        if (name.startsWith('item[')) {
            // Parse item[index][key]
            const match = name.match(/item\[(\d+)\]\[(\w+)\]/);
            if (match) {
                const index = parseInt(match[1]);
                const field = match[2];
                if (!items[index]) items[index] = {};
                items[index][field] = value;
            }
        } else {
            data[name] = value;
        }
    }

    if (items.length > 0 || document.getElementById(`items-${key}`)) {
        // Filter out empty slots if any (though loop above handles it mostly)
        data.items = items.filter(i => i !== undefined);
    }

    try {
        const response = await fetch(`/api/update-section/${key}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        const result = await response.json();
        if (result.success) {
            alert('Settings saved successfully!');
        } else {
            alert('Failed to save settings: ' + result.error);
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred while saving.');
    }
}

async function uploadProfilePic() {
    const input = document.getElementById('profile-pic-input');
    if (!input.files || input.files.length === 0) {
        alert('Please select a file first.');
        return;
    }

    const formData = new FormData();
    formData.append('file', input.files[0]);

    try {
        const response = await fetch('/api/upload-profile-pic', {
            method: 'POST',
            body: formData
        });
        const result = await response.json();
        if (result.success) {
            alert('Profile picture uploaded successfully!');
            // Update preview if exists
            const img = document.querySelector('.about-image img');
            if (img) img.src = result.url;
        } else {
            alert('Upload failed: ' + result.error);
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred during upload.');
    }
}

async function uploadResume() {
    const input = document.getElementById('resume-input');
    if (!input.files || input.files.length === 0) {
        alert('Please select a PDF file first.');
        return;
    }

    const formData = new FormData();
    formData.append('file', input.files[0]);

    try {
        const response = await fetch('/api/upload-resume', {
            method: 'POST',
            body: formData
        });
        const result = await response.json();
        if (result.success) {
            alert('Resume uploaded successfully!');
            // Update the CTA link in the form if it is visible
            const ctaLinkInput = document.querySelector('input[name="cta_link"]');
            if (ctaLinkInput) ctaLinkInput.value = result.url;
        } else {
            alert('Upload failed: ' + result.error);
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred during upload.');
    }
}

function addItem(key) {
    const container = document.getElementById(`items-${key}`);
    const timestamp = Date.now();
    const schema = sectionSchemas[key] || ['value'];

    const div = document.createElement('div');
    div.className = 'item-entry';

    let html = `<button type="button" class="remove-btn" onclick="this.parentElement.remove()">&times;</button>`;

    schema.forEach(field => {
        const isLong = ['description', 'content', 'feedback', 'excerpt'].includes(field);
        html += `
        <div class="form-group">
            <label>${field.charAt(0).toUpperCase() + field.slice(1)}</label>
            ${isLong ?
                `<textarea name="item[${timestamp}][${field}]" rows="3"></textarea>` :
                `<input type="text" name="item[${timestamp}][${field}]">`}
        </div>`;
    });

    html += `
    <div class="item-extra-fields"></div>
    <button type="button" class="btn-xs" onclick="addItemCustomField(this, ${timestamp})">+ Add Custom Detail</button>
    `;

    div.innerHTML = html;
    container.appendChild(div);
}

function addItemCustomField(btn, timestamp) {
    const container = btn.previousElementSibling;
    const key = prompt("Enter the detail name (e.g., 'Technologies', 'Role Impact'):");
    if (!key) return;

    const div = document.createElement('div');
    div.className = 'form-group custom-field-entry';
    const safeKey = key.toLowerCase().replace(/\s+/g, '_');
    div.innerHTML = `
        <label>${key.charAt(0).toUpperCase() + key.slice(1)} (Custom)</label>
        <div style="display: flex; gap: 0.5rem;">
            <input type="text" name="item[${timestamp}][${safeKey}]" placeholder="Enter value">
            <button type="button" class="remove-btn" onclick="this.parentElement.parentElement.remove()" style="position: static;">&times;</button>
        </div>
    `;
    container.appendChild(div);
}

function addCustomField(sectionId) {
    const container = document.getElementById(`custom-fields-${sectionId}`);
    const key = prompt("Enter the section field name (e.g., 'Twitter', 'Github'):");
    if (!key) return;

    const div = document.createElement('div');
    div.className = 'form-group custom-field-entry';
    const safeKey = key.toLowerCase().replace(/\s+/g, '_');
    div.innerHTML = `
        <label>${key.charAt(0).toUpperCase() + key.slice(1)} (Custom)</label>
        <div style="display: flex; gap: 0.5rem;">
            <input type="text" name="${safeKey}" placeholder="Enter value">
            <button type="button" class="remove-btn" onclick="this.parentElement.parentElement.remove()" style="position: static;">&times;</button>
        </div>
    `;
    container.appendChild(div);
}
