import json
from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)

# --- Configuration ---
DATA_FILE = 'medical_records.json'
OWNER_NAME = "Solomon Worku"

# --- Helper Functions ---
def load_records():
    """Loads medical records from the JSON file."""
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        print(f"Warning: {DATA_FILE} is empty or malformed. Starting with empty records.")
        return []

def save_records(records):
    """Saves medical records to the JSON file."""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(records, f, indent=4, ensure_ascii=False)

# Initialize records on startup
medical_records = load_records()

# --- API Endpoints ---

@app.route('/')
def home():
    """Welcome message and owner info."""
    return jsonify({
        "message": f"Welcome to Solomon Worku's Medical Records Management System!",
        "version": "1.0",
        "owner": OWNER_NAME,
        "available_endpoints": [
            "GET /records - Get all records or filter by disease",
            "POST /records - Add a new record",
            "GET /records/<patient_id> - Get records for a specific patient"
        ]
    })

@app.route('/records', methods=['GET', 'POST'])
def handle_records():
    """
    Handles GET requests for filtering/retrieving records and POST requests for adding new records.
    """
    global medical_records # Declare intent to modify the global variable

    if request.method == 'POST':
        # Add a new medical record
        new_record = request.json
        if not new_record:
            return jsonify({"error": "No data provided"}), 400

        # Basic validation (can be expanded)
        required_fields = ["patient_id", "patient_name", "disease", "diagnosis", "date"]
        if not all(field in new_record for field in required_fields):
            return jsonify({"error": f"Missing required fields. Needed: {', '.join(required_fields)}"}), 400

        # Add a unique ID and timestamp if not provided
        new_record['record_id'] = str(len(medical_records) + 1) # Simple unique ID
        new_record['timestamp'] = datetime.now().isoformat()

        medical_records.append(new_record)
        save_records(medical_records)
        return jsonify({"message": "Record added successfully", "record": new_record}), 201

    elif request.method == 'GET':
        # Retrieve medical records, with optional filtering by disease
        disease_filter = request.args.get('disease')
        patient_id_filter = request.args.get('patient_id') # Can also filter by patient_id here

        filtered_records = medical_records

        if disease_filter:
            filtered_records = [
                record for record in filtered_records
                if disease_filter.lower() in record.get('disease', '').lower()
            ]
        
        if patient_id_filter:
            filtered_records = [
                record for record in filtered_records
                if patient_id_filter == record.get('patient_id')
            ]

        return jsonify(filtered_records)

@app.route('/records/<string:patient_id>', methods=['GET'])
def get_patient_records(patient_id):
    """Retrieves all records for a specific patient ID."""
    patient_records = [
        record for record in medical_records
        if record.get('patient_id') == patient_id
    ]
    if not patient_records:
        return jsonify({"message": f"No records found for patient ID: {patient_id}"}), 404
    return jsonify(patient_records)

# --- Run the application ---
if __name__ == '__main__':
    app.run(debug=True) # debug=True allows auto-reloading and better error messages
    <!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Solomon Worku's Medical Records App</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        h1 { color: #333; }
        form { margin-bottom: 20px; padding: 15px; border: 1px solid #ccc; border-radius: 8px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input[type="text"], textarea { width: 100%; padding: 8px; margin-bottom: 10px; border: 1px solid #ddd; border-radius: 4px; box-sizing: border-box; }
        button { padding: 10px 15px; background-color: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; }
        button:hover { background-color: #0056b3; }
        #recordsDisplay { margin-top: 20px; border-top: 1px solid #eee; padding-top: 20px; }
        .record-card { background-color: #f9f9f9; border: 1px solid #eee; padding: 10px; margin-bottom: 10px; border-radius: 5px; }
        .record-card h3 { margin-top: 0; color: #007bff; }
        .filter-section { margin-top: 30px; padding: 15px; border: 1px solid #ccc; border-radius: 8px; background-color: #e9ecef; }
    </style>
</head>
<body>
    <h1>Solomon Worku's Medical Records Management</h1>

    <form id="addRecordForm">
        <h2>Add New Medical Record</h2>
        <label for="patientId">Patient ID:</label>
        <input type="text" id="patientId" required>

        <label for="patientName">Patient Name:</label>
        <input type="text" id="patientName" required>

        <label for="disease">Disease:</label>
        <input type="text" id="disease" required>

        <label for="diagnosis">Diagnosis:</label>
        <textarea id="diagnosis" rows="3" required></textarea>

        <label for="recordDate">Date (YYYY-MM-DD):</label>
        <input type="text" id="recordDate" placeholder="e.g., 2023-10-27" required>

        <button type="submit">Add Record</button>
    </form>

    <div class="filter-section">
        <h2>Filter Records</h2>
        <label for="filterDisease">Filter by Disease:</label>
        <input type="text" id="filterDisease" placeholder="e.g., Diabetes, Heart Disease">
        <button onclick="fetchRecords()">Search by Disease</button>
        <button onclick="fetchAllRecords()">Show All Records</button>
    </div>

    <div id="recordsDisplay">
        <h2>Medical Records</h2>
        <!-- Records will be displayed here -->
    </div>

    <script>
        const API_BASE_URL = 'http://127.0.0.1:5000'; // Flask backend URL

        async function addRecord(event) {
            event.preventDefault(); // Prevent default form submission

            const record = {
                patient_id: document.getElementById('patientId').value,
                patient_name: document.getElementById('patientName').value,
                disease: document.getElementById('disease').value,
                diagnosis: document.getElementById('diagnosis').value,
                date: document.getElementById('recordDate').value
            };

            try {
                const response = await fetch(`${API_BASE_URL}/records`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(record)
                });

                const data = await response.json();
                if (response.ok) {
                    alert('Record added successfully!');
                    document.getElementById('addRecordForm').reset(); // Clear form
                    fetchAllRecords(); // Refresh the displayed records
                } else {
                    alert('Error adding record: ' + data.error);
                }
            } catch (error) {
                console.error('Network error:', error);
                alert('Failed to connect to the server.');
            }
        }

        async function fetchRecords() {
            const filterDisease = document.getElementById('filterDisease').value;
            let url = `${API_BASE_URL}/records`;
            if (filterDisease) {
                url += `?disease=${encodeURIComponent(filterDisease)}`;
            }

            try {
                const response = await fetch(url);
                const records = await response.json();
                displayRecords(records);
            } catch (error) {
                console.error('Error fetching records:', error);
                document.getElementById('recordsDisplay').innerHTML = '<p>Failed to load records.</p>';
            }
        }

        function fetchAllRecords() {
            document.getElementById('filterDisease').value = ''; // Clear filter
            fetchRecords();
        }

        function displayRecords(records) {
            const displayDiv = document.getElementById('recordsDisplay');
            displayDiv.innerHTML = ''; // Clear previous records

            if (records.length === 0) {
                displayDiv.innerHTML = '<p>No records found.</p>';
                return;
            }

            records.forEach(record => {
                const card = document.createElement('div');
                card.className = 'record-card';
                card.innerHTML = `
                    <h3>Patient: ${record.patient_name} (ID: ${record.patient_id})</h3>
                    <p><strong>Disease:</strong> ${record.disease}</p>
                    <p><strong>Diagnosis:</strong> ${record.diagnosis}</p>
                    <p><strong>Date:</strong> ${record.date}</p>
                    <p><small>Record ID: ${record.record_id} | Timestamp: ${new Date(record.timestamp).toLocaleString()}</small></p>
                `;
                displayDiv.appendChild(card);
            });
        }

        // Attach event listener for form submission
        document.getElementById('addRecordForm').addEventListener('submit', addRecord);

        // Fetch all records when the page loads
        document.addEventListener('DOMContentLoaded', fetchAllRecords);
    </script>
</body>
</html>