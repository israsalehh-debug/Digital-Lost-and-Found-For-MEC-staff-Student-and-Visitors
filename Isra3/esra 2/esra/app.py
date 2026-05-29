import os
import sys
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from werkzeug.utils import secure_filename
from pymongo import MongoClient
from bson.objectid import ObjectId

from config import Config


app = Flask(__name__)
app.config.from_object(Config)


if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

try:

    client = MongoClient(app.config['MONGO_URI'], serverSelectionTimeoutMS=3000)
    
    client.admin.command('ping')
    db = client[app.config['DATABASE_NAME']]
    items_collection = db['items']
    print("✅ [SUCCESS] Established solid connection to MongoDB database.")
    USING_MOCK_DB = False
except Exception as e:
    print("\n" + "="*60)
    print(f"⚠️  [ERROR] Could not connect to MongoDB: {e}")
    print("⚠️  MongoDB must be running and reachable at the URI configured by MONGO_URI.")
    if app.config.get('REQUIRE_MONGO'):
        print("⚠️  REQUIRE_MONGO=True; the app will not start without a database connection.")
        print("="*60 + "\n")
        sys.exit(1)
    print("⚠️  For instant local testing, the system will use an in-memory mock DB!")
    print("="*60 + "\n")
    USING_MOCK_DB = True
    

    class MockCollection:
        def __init__(self):

            self.data = [
                {
                    "_id": "mock1",
                    "itemName": "Sample Black Leather Wallet",
                    "category": "Accessories",
                    "description": "Contains a student ID card for Sarah A. Found near library entrance.",
                    "dateLost": "2026-05-12",
                    "location": "Library Ground Floor",
                    "status": "Found",
                    "image_filename": "",
                    "createdAt": datetime.now()
                },
                {
                    "_id": "mock2",
                    "itemName": "Apple Airpods Pro",
                    "category": "Electronics",
                    "description": "White airpods in a purple silicon case.",
                    "dateLost": "2026-05-10",
                    "location": "MEC Food Court",
                    "status": "Lost",
                    "image_filename": "",
                    "createdAt": datetime.now()
                }
            ]
            
        def find(self, query=None):
            if not query:
                return sorted(self.data, key=lambda x: x.get('createdAt'), reverse=True)
            
            results = []
            for item in self.data:
                matches = True
                for key, val in query.items():
                   
                    if isinstance(val, dict) and '$regex' in val:
                        pat = val['$regex'].lower()
                        
                        if key == '$or':
                            or_match = False
                            for sub_q in val['$or']:
                                for k, v in sub_q.items():
                                    if v['$regex'].lower() in item.get(k, '').lower():
                                        or_match = True
                            matches = or_match
                        else:
                            if pat not in item.get(key, '').lower():
                                matches = False
                    elif key == '$or':
                        or_match = False
                        for cond in val:
                            k = list(cond.keys())[0]
                            regex_val = cond[k]['$regex'].lower()
                            if regex_val in item.get(k, '').lower():
                                or_match = True
                        if not or_match:
                            matches = False
                    else:
                        if item.get(key) != val:
                            matches = False
                if matches:
                    results.append(item)
            return sorted(results, key=lambda x: x.get('createdAt'), reverse=True)
            
        def count_documents(self, query):
            return len(self.find(query))
            
        def insert_one(self, document):
            import uuid
            document['_id'] = str(uuid.uuid4())
            document['createdAt'] = datetime.now()
            self.data.append(document)
            return True
            
        def update_one(self, filter_q, update_q):
            target_id = filter_q.get('_id')
            new_status = update_q.get('$set', {}).get('status')
            for item in self.data:
                if str(item['_id']) == str(target_id):
                    item['status'] = new_status
                    return True
            return False

    items_collection = MockCollection()


def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def get_db_stats():
    """Collect stats summary for dashboards and home indicators."""
    return {
        'lost': items_collection.count_documents({'status': 'Lost'}),
        'found': items_collection.count_documents({'status': 'Found'}),
        'returned': items_collection.count_documents({'status': 'Returned'}),
        'total': items_collection.count_documents({})
    }

def login_required(f):
    """Decorator to restrict access to authenticated users (Students or Staff)."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            flash("Access Restricted: Please log into the portal to continue.", "danger")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def security_required(f):
    """Decorator to restrict access strictly to Security Personnel."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in') or session.get('role') != 'security':
            flash("Strict Access Warning: Administrative clearance required.", "danger")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function



@app.route('/')
def index():
    """Landing Homepage: Showcases stats and directions."""
    stats = get_db_stats()
    return render_template('index.html', stats=stats)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handle Unified Portal authentication."""
    if session.get('logged_in'):
        if session.get('role') == 'security':
            return redirect(url_for('dashboard'))
        return redirect(url_for('user_dashboard'))

    if request.method == 'POST':
        role = request.form.get('role', 'user')
        username = request.form.get('username', '').strip().lower()
        password = request.form.get('password', '').strip()

       
        if role == 'security':
            if username == 'admin' and password == 'admin123':
                session['logged_in'] = True
                session['username'] = 'Admin Security'
                session['role'] = 'security'
                flash("Authenticated: Welcome to the Command Dashboard.", "success")
                return redirect(url_for('dashboard'))
            else:
                flash("Invalid Credentials for Security Personnel.", "danger")

       
        else:
            if username == 'user' and password == 'user123':
                session['logged_in'] = True
                session['username'] = 'Sarah A. (Student)' # Example student name
                session['role'] = 'user'
                flash("Welcome back to the Student Portal.", "success")
                return redirect(url_for('user_dashboard'))
            # Cool factor: Allow ANY new student string for quick classroom demo testing!
            elif username and len(password) > 2:
                session['logged_in'] = True
                session['username'] = username.capitalize()
                session['role'] = 'user'
                flash(f"Temporary Portal Profile created for '{username.capitalize()}'.", "success")
                return redirect(url_for('user_dashboard'))
            else:
                flash("Identification failed. Provide valid ID and Password.", "danger")

    return render_template('login.html')

@app.route('/logout')
def logout():
    """Terminate active credentials session."""
    session.clear()
    flash("You have been securely logged out.", "success")
    return redirect(url_for('index'))

@app.route('/report', methods=['GET'])
@login_required
def report():
    """Render the Report Lost Item submission page."""
    return render_template('report.html')

@app.route('/submit-report', methods=['POST'])
@login_required
def submit_report():
    """Handle form submission via POST, extract data, save image, and write to database."""
  
    item_name = request.form.get('itemName', '').strip()
    category = request.form.get('category', '')
    date_lost = request.form.get('dateLost', '')
    location = request.form.get('location', '') # Extract selected Location from dropdown
    description = request.form.get('description', '').strip()
    

    if not all([item_name, category, date_lost, location, description]):
        flash("Error: Please fill out all mandatory fields.", "danger")
        return redirect(url_for('report'))

   
    image_filename = ""
    if 'itemImage' in request.files:
        file = request.files['itemImage']
        if file and file.filename != '':
            if allowed_file(file.filename):
             
                timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                original_sec_name = secure_filename(file.filename)
                image_filename = f"{timestamp}_{original_sec_name}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))
            else:
                flash("Caution: Image type not supported. Report logged without visual attach.", "error")

    report_payload = {
        "itemName": item_name,
        "category": category,
        "dateLost": date_lost,
        "location": location,
        "description": description,
        "image_filename": image_filename,
        "status": "Lost",
        "reportedBy": session.get('username', 'Anonymous'),
        "createdAt": datetime.now()
    }

  
    try:
        items_collection.insert_one(report_payload)
        flash(f"Success! Your report for '{item_name}' at {location} has been securely logged.", "success")
        return redirect(url_for('user_dashboard'))
    except Exception as e:
        flash(f"Database communication failure: {e}", "danger")
        return redirect(url_for('report'))

@app.route('/my-reports', methods=['GET'])
@login_required
def user_dashboard():
    """Student Dashboard listing all logs reported ONLY by the current active user."""
    username = session.get('username', 'Anonymous')
    
    try:
        if USING_MOCK_DB:
           
            all_items = items_collection.find({})
            items = [i for i in all_items if i.get('reportedBy') == username]
        else:
            items = list(items_collection.find({'reportedBy': username}).sort('createdAt', -1))
    except Exception as e:
        items = []
        flash(f"Failed to query your personal logs: {e}", "danger")
        
    user_stats = {
        'lost': sum(1 for i in items if i.get('status') == 'Lost'),
        'found': sum(1 for i in items if i.get('status') == 'Found'),
        'returned': sum(1 for i in items if i.get('status') == 'Returned'),
        'total': len(items)
    }
    return render_template('user_dashboard.html', items=items, stats=user_stats)

@app.route('/gallery', methods=['GET'])
def gallery():
    """Filterable search repository of reported and found property items."""
    # Parse request query params
    query = request.args.get('query', '').strip()
    category = request.args.get('category', '')
    status = request.args.get('status', '')

    db_query = {}
    
    if query:
        
        db_query['$or'] = [
            {'itemName': {'$regex': query, '$options': 'i'}},
            {'description': {'$regex': query, '$options': 'i'}}
        ]
    
    if category:
        db_query['category'] = category
        
    if status:
        db_query['status'] = status

 
    try:
        if USING_MOCK_DB:
           
            items = items_collection.find(db_query)
        else:
            
            items = list(items_collection.find(db_query).sort('createdAt', -1))
    except Exception as e:
        items = []
        flash(f"Failed to pull repository items: {e}", "danger")

    return render_template('gallery.html', 
                           items=items, 
                           query=query, 
                           category=category, 
                           status=status)

@app.route('/dashboard', methods=['GET'])
@security_required
def dashboard():
    """Administrative dashboard listing all logs and supporting controls."""
    try:
        if USING_MOCK_DB:
            items = items_collection.find({})
        else:
            items = list(items_collection.find({}).sort('createdAt', -1))
    except Exception as e:
        items = []
        flash(f"Failed to fetch dashboard logs: {e}", "danger")
        
    stats = get_db_stats()
    return render_template('dashboard.html', items=items, stats=stats)

@app.route('/update-status/<item_id>', methods=['POST'])
@security_required
def update_status(item_id):
    """REST Endpoint triggered from JS Fetch to update item statuses instantly."""
    data = request.get_json()
    if not data or 'status' not in data:
        return jsonify({'success': False, 'error': 'Missing status field'}), 400
        
    new_status = data['status']
    if new_status not in ['Lost', 'Found', 'Returned']:
        return jsonify({'success': False, 'error': 'Invalid status value'}), 400

    try:
        if USING_MOCK_DB:
            result = items_collection.update_one({'_id': item_id}, {'$set': {'status': new_status}})
            if result:
                return jsonify({'success': True})
            return jsonify({'success': False, 'error': 'Item not found'}), 404
        else:
           
            res = items_collection.update_one(
                {'_id': ObjectId(item_id)},
                {'$set': {'status': new_status}}
            )
            if res.modified_count > 0 or res.matched_count > 0:
                return jsonify({'success': True})
            return jsonify({'success': False, 'error': 'Record match failed'}), 404
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
  
    print("Starting Flask Development Server...")
    app.run(host='0.0.0.0', port=5001, debug=True)
