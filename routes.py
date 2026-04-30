from flask import Blueprint, request, jsonify, render_template
from functools import wraps
from sqlalchemy.exc import IntegrityError
from models import db, Teacher, Student
from logic import validate_id, validate_name, dms_to_decimal, validate_coordinates, calculate_distance

api_blueprint = Blueprint('api', __name__)

# HTTP Status Constants
STATUS_OK = 200
STATUS_CREATED = 201
STATUS_BAD_REQUEST = 400
STATUS_UNAUTHORIZED = 401
STATUS_NOT_FOUND = 404
STATUS_CONFLICT = 409

def teacher_required(f):
    """Auth check: verifies 'Teacher-ID' header exists and is valid."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_id = request.headers.get('Teacher-ID')
        if not auth_id or not Teacher.query.get(auth_id):
            return jsonify({"error": "Unauthorized Access"}), STATUS_UNAUTHORIZED
        return f(*args, **kwargs)
    return decorated_function

@api_blueprint.route('/')
def index():
    return render_template('index.html')

@api_blueprint.route('/manage_registration')
def admin_portal():
    return render_template('admin.html')

@api_blueprint.route('/add_teacher', methods=['POST'])
def add_teacher():
    data = request.get_json()
    
    # Input validation
    if not validate_id(data.get('id')) or \
       not validate_name(data.get('first_name')) or \
       not validate_name(data.get('last_name')):
        return jsonify({"error": "Invalid Input"}), STATUS_BAD_REQUEST
    
    # Global ID uniqueness check
    if Teacher.query.get(data.get('id')) or Student.query.get(data.get('id')):
        return jsonify({"error": "ID already registered"}), STATUS_CONFLICT
    
    try:
        new_t = Teacher(id=data['id'], first_name=data['first_name'], 
                        last_name=data['last_name'], classroom=data.get('classroom'))
        db.session.add(new_t)
        db.session.commit()
        return jsonify({'message': 'Teacher created'}), STATUS_CREATED
    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Persistence error'}), STATUS_CONFLICT

@api_blueprint.route('/add_student', methods=['POST'])
def add_student():
    data = request.get_json()
    
    if not validate_id(data.get('id')) or \
       not validate_name(data.get('first_name')) or \
       not validate_name(data.get('last_name')):
        return jsonify({"error": "Invalid Input"}), STATUS_BAD_REQUEST
    
    if Teacher.query.get(data.get('id')) or Student.query.get(data.get('id')):
        return jsonify({"error": "ID already registered"}), STATUS_CONFLICT
    
    try:
        new_s = Student(id=data['id'], first_name=data['first_name'], 
                        last_name=data['last_name'], classroom=data.get('classroom'))
        db.session.add(new_s)
        db.session.commit()
        return jsonify({'message': 'Student created'}), STATUS_CREATED
    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Persistence error'}), STATUS_CONFLICT

@api_blueprint.route('/my_classroom', methods=['GET'])
@teacher_required
def get_my_classroom():
    """Returns classroom students with distance and safety flags."""
    t_id = request.headers.get('Teacher-ID')
    teacher = Teacher.query.get(t_id)
    students = Student.query.filter_by(classroom=teacher.classroom).all()
    
    results = []
    for s in students:
        dist = None
        is_danger = False
        if teacher.latitude and s.latitude:
            dist = calculate_distance(teacher.latitude, teacher.longitude, s.latitude, s.longitude)
            if dist > 3.0: is_danger = True
        
        results.append({
            "id": s.id, "name": f"{s.first_name} {s.last_name}",
            "location": {"lat": s.latitude, "lng": s.longitude},
            "distance": round(dist, 2) if dist is not None else None,
            "is_danger": is_danger
        })
    
    return jsonify({
        "teacher": {"name": teacher.first_name, "location": {"lat": teacher.latitude, "lng": teacher.longitude}},
        "students": results
    }), STATUS_OK

@api_blueprint.route('/student/<id>', methods=['GET'])
@teacher_required
def get_student(id):
    """Fetch specific student details."""
    s = Student.query.get(id)
    if not s:
        return jsonify({"error": "Student not found"}), STATUS_NOT_FOUND
    return jsonify({
        "id": s.id,
        "first_name": s.first_name,
        "last_name": s.last_name,
        "classroom": s.classroom,
        "location": {"lat": s.latitude, "lng": s.longitude}
    }), STATUS_OK

@api_blueprint.route('/teacher/<id>', methods=['GET'])
@teacher_required
def get_teacher(id):
    """Fetch specific teacher details."""
    t = Teacher.query.get(id)
    if not t:
        return jsonify({"error": "Teacher not found"}), STATUS_NOT_FOUND
    return jsonify({
        "id": t.id,
        "first_name": t.first_name,
        "last_name": t.last_name,
        "classroom": t.classroom,
        "location": {"lat": t.latitude, "lng": t.longitude}
    }), STATUS_OK

@api_blueprint.route('/participants', methods=['GET'])
@teacher_required
def get_all_participants():
    """Fetch all registered teachers and students."""
    teachers = Teacher.query.all()
    students = Student.query.all()
    
    return jsonify({
        "teachers": [{
            "id": t.id, 
            "name": f"{t.first_name} {t.last_name}", 
            "classroom": t.classroom
        } for t in teachers],
        "students": [{
            "id": s.id, 
            "name": f"{s.first_name} {s.last_name}", 
            "classroom": s.classroom
        } for s in students]
    }), STATUS_OK@api_blueprint.route('/student/<id>', methods=['GET'])
@teacher_required
def get_student(id):
    """Fetch specific student details."""
    s = Student.query.get(id)
    if not s:
        return jsonify({"error": "Student not found"}), STATUS_NOT_FOUND
    return jsonify({
        "id": s.id,
        "first_name": s.first_name,
        "last_name": s.last_name,
        "classroom": s.classroom,
        "location": {"lat": s.latitude, "lng": s.longitude}
    }), STATUS_OK

@api_blueprint.route('/teacher/<id>', methods=['GET'])
@teacher_required
def get_teacher(id):
    """Fetch specific teacher details."""
    t = Teacher.query.get(id)
    if not t:
        return jsonify({"error": "Teacher not found"}), STATUS_NOT_FOUND
    return jsonify({
        "id": t.id,
        "first_name": t.first_name,
        "last_name": t.last_name,
        "classroom": t.classroom,
        "location": {"lat": t.latitude, "lng": t.longitude}
    }), STATUS_OK

@api_blueprint.route('/participants', methods=['GET'])
@teacher_required
def get_all_participants():
    """Fetch all registered teachers and students."""
    teachers = Teacher.query.all()
    students = Student.query.all()
    
    return jsonify({
        "teachers": [{
            "id": t.id, 
            "name": f"{t.first_name} {t.last_name}", 
            "classroom": t.classroom
        } for t in teachers],
        "students": [{
            "id": s.id, 
            "name": f"{s.first_name} {s.last_name}", 
            "classroom": s.classroom
        } for s in students]
    }), STATUS_OK

@api_blueprint.route('/parent_view/<s_id>', methods=['GET'])
def parent_view(s_id):
    """Public access for student location tracking."""
    s = Student.query.get(s_id)
    if not s: return jsonify({"error": "Student not found"}), STATUS_NOT_FOUND
    return jsonify({
        "name": f"{s.first_name} {s.last_name}",
        "location": {"lat": s.latitude, "lng": s.longitude}
    }), STATUS_OK

@api_blueprint.route('/update_location', methods=['POST'])
def update_location():
    """DMS to Decimal update for students with safety checks."""
    data = request.get_json()
    
    # Verify student exists
    s = Student.query.get(data.get('ID'))
    if not s:
        return jsonify({"error": "Student not found"}), STATUS_NOT_FOUND
    
    # Defensive extraction of nested coordinates
    coords = data.get('Coordinates', {})
    lat_dms = coords.get('Latitude', {})
    lng_dms = coords.get('Longitude', {})

    if not lat_dms or not lng_dms:
        return jsonify({"error": "Incomplete coordinate data"}), STATUS_BAD_REQUEST

    try:
        # Convert DMS components to Decimal
        lat = dms_to_decimal(lat_dms.get('Degrees'), lat_dms.get('Minutes'), lat_dms.get('Seconds'))
        lng = dms_to_decimal(lng_dms.get('Degrees'), lng_dms.get('Minutes'), lng_dms.get('Seconds'))
        
        # Sanity check for Israeli boundaries
        if not validate_coordinates(lat, lng):
            return jsonify({"error": "Coordinates out of bounds"}), STATUS_BAD_REQUEST
            
        s.latitude, s.longitude = lat, lng
        db.session.commit()
        return jsonify({"message": "Location updated"}), STATUS_OK
        
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "Invalid coordinate format"}), STATUS_BAD_REQUEST

@api_blueprint.route('/update_teacher_location', methods=['POST'])
def update_teacher_location():
    """DMS to Decimal update for teachers using header identification."""
    t_id = request.headers.get('Teacher-ID')
    t = Teacher.query.get(t_id)
    
    if not t:
        return jsonify({"error": "Unauthorized"}), STATUS_UNAUTHORIZED
    
    data = request.get_json()
    coords = data.get('Coordinates', {})
    lat_dms = coords.get('Latitude', {})
    lng_dms = coords.get('Longitude', {})

    if not lat_dms or not lng_dms:
        return jsonify({"error": "Missing coordinates"}), STATUS_BAD_REQUEST

    try:
        lat = dms_to_decimal(lat_dms.get('Degrees'), lat_dms.get('Minutes'), lat_dms.get('Seconds'))
        lng = dms_to_decimal(lng_dms.get('Degrees'), lng_dms.get('Minutes'), lng_dms.get('Seconds'))
        
        t.latitude, t.longitude = lat, lng
        db.session.commit()
        return jsonify({"message": "Teacher location updated"}), STATUS_OK
        
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "Invalid format"}), STATUS_BAD_REQUEST