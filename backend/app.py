from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime, timedelta
import bcrypt
import jwt
import os
from dotenv import load_dotenv
import logging

load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Rate limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

# MongoDB connection
mongo_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
client = MongoClient(mongo_uri)
db = client.video_app

# JWT configuration
JWT_SECRET = os.getenv('JWT_SECRET', 'your-secret-key-change-in-production')
JWT_REFRESH_SECRET = os.getenv('JWT_REFRESH_SECRET', 'your-refresh-secret-key-change-in-production')
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION = timedelta(hours=1)
JWT_REFRESH_EXPIRATION = timedelta(days=7)

# Helper functions
def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password, password_hash):
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))

def generate_token(user_id, is_refresh=False):
    secret = JWT_REFRESH_SECRET if is_refresh else JWT_SECRET
    expiration = JWT_REFRESH_EXPIRATION if is_refresh else JWT_EXPIRATION
    payload = {
        'user_id': str(user_id),
        'exp': datetime.utcnow() + expiration,
        'iat': datetime.utcnow(),
        'type': 'refresh' if is_refresh else 'access'
    }
    return jwt.encode(payload, secret, algorithm=JWT_ALGORITHM)

def verify_token(token, is_refresh=False):
    try:
        secret = JWT_REFRESH_SECRET if is_refresh else JWT_SECRET
        payload = jwt.decode(token, secret, algorithms=[JWT_ALGORITHM])
        if payload.get('type') != ('refresh' if is_refresh else 'access'):
            return None
        return payload
    except jwt.ExpiredSignatureError:
        logger.warning(f"Expired token attempt")
        return None
    except jwt.InvalidTokenError:
        logger.warning(f"Invalid token attempt")
        return None

def require_auth(f):
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'No authorization header'}), 401
        
        try:
            token = auth_header.split(' ')[1]
        except IndexError:
            return jsonify({'error': 'Invalid authorization header format'}), 401
        
        payload = verify_token(token)
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        request.user_id = payload['user_id']
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

# Initialize database with sample videos
def init_database():
    if db.videos.count_documents({}) == 0:
        sample_videos = [
            {
                'title': 'How Startups Fail',
                'description': 'Lessons from real founders about common startup mistakes',
                'youtube_id': 'dQw4w9WgXcQ',  # Sample video ID
                'thumbnail_url': 'https://img.youtube.com/vi/dQw4w9WgXcQ/maxresdefault.jpg',
                'is_active': True,
                'created_at': datetime.utcnow()
            },
            {
                'title': 'Building Scalable APIs',
                'description': 'Best practices for designing and implementing scalable REST APIs',
                'youtube_id': 'jNQXAC9IVRw',  # Sample video ID
                'thumbnail_url': 'https://img.youtube.com/vi/jNQXAC9IVRw/maxresdefault.jpg',
                'is_active': True,
                'created_at': datetime.utcnow()
            }
        ]
        db.videos.insert_many(sample_videos)
        logger.info("Sample videos inserted")

# Auth endpoints
@app.route('/auth/signup', methods=['POST'])
@limiter.limit("5 per minute")
def signup():
    try:
        data = request.json
        name = data.get('name')
        email = data.get('email')
        password = data.get('password')
        
        if not all([name, email, password]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Check if user exists
        if db.users.find_one({'email': email}):
            return jsonify({'error': 'User already exists'}), 409
        
        # Create user
        user = {
            'name': name,
            'email': email,
            'password_hash': hash_password(password),
            'created_at': datetime.utcnow()
        }
        result = db.users.insert_one(user)
        user_id = str(result.inserted_id)
        
        # Generate tokens
        access_token = generate_token(user_id)
        refresh_token = generate_token(user_id, is_refresh=True)
        
        logger.info(f"New user registered: {email}")
        
        return jsonify({
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': {
                'id': user_id,
                'name': name,
                'email': email
            }
        }), 201
    except Exception as e:
        logger.error(f"Signup error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/auth/login', methods=['POST'])
@limiter.limit("5 per minute")
def login():
    try:
        data = request.json
        email = data.get('email')
        password = data.get('password')
        
        if not all([email, password]):
            return jsonify({'error': 'Missing email or password'}), 400
        
        user = db.users.find_one({'email': email})
        if not user or not verify_password(password, user['password_hash']):
            logger.warning(f"Failed login attempt for: {email}")
            return jsonify({'error': 'Invalid credentials'}), 401
        
        user_id = str(user['_id'])
        access_token = generate_token(user_id)
        refresh_token = generate_token(user_id, is_refresh=True)
        
        logger.info(f"User logged in: {email}")
        
        return jsonify({
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': {
                'id': user_id,
                'name': user['name'],
                'email': user['email']
            }
        }), 200
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/auth/me', methods=['GET'])
@require_auth
def get_me():
    try:
        user = db.users.find_one({'_id': ObjectId(request.user_id)})
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'id': str(user['_id']),
            'name': user['name'],
            'email': user['email']
        }), 200
    except Exception as e:
        logger.error(f"Get me error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/auth/refresh', methods=['POST'])
def refresh_token():
    try:
        data = request.json
        refresh_token = data.get('refresh_token')
        
        if not refresh_token:
            return jsonify({'error': 'Missing refresh token'}), 400
        
        payload = verify_token(refresh_token, is_refresh=True)
        if not payload:
            return jsonify({'error': 'Invalid or expired refresh token'}), 401
        
        user_id = payload['user_id']
        new_access_token = generate_token(user_id)
        
        return jsonify({
            'access_token': new_access_token
        }), 200
    except Exception as e:
        logger.error(f"Refresh token error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/auth/logout', methods=['POST'])
@require_auth
def logout():
    # In a production system, you would invalidate the token in a blacklist
    # For this assignment, we'll just return success
    logger.info(f"User logged out: {request.user_id}")
    return jsonify({'message': 'Logged out successfully'}), 200

# Video endpoints
@app.route('/dashboard', methods=['GET'])
@require_auth
def get_dashboard():
    try:
        # Get 2 active videos
        videos = list(db.videos.find({'is_active': True}).limit(2).sort('created_at', -1))
        
        video_list = []
        for video in videos:
            video_list.append({
                'id': str(video['_id']),
                'title': video['title'],
                'description': video['description'],
                'thumbnail_url': video['thumbnail_url']
            })
        
        return jsonify({'videos': video_list}), 200
    except Exception as e:
        logger.error(f"Dashboard error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/video/<video_id>/stream', methods=['GET'])
@require_auth
def get_video_stream(video_id):
    try:
        video = db.videos.find_one({'_id': ObjectId(video_id), 'is_active': True})
        if not video:
            return jsonify({'error': 'Video not found'}), 404
        
        # Generate a signed playback token (valid for 1 hour)
        playback_token = jwt.encode({
            'video_id': video_id,
            'youtube_id': video['youtube_id'],
            'exp': datetime.utcnow() + timedelta(hours=1),
            'iat': datetime.utcnow()
        }, JWT_SECRET, algorithm=JWT_ALGORITHM)
        
        # Return token instead of direct YouTube URL
        # The app will use this token to request the actual stream
        return jsonify({
            'video_id': video_id,
            'playback_token': playback_token,
            'title': video['title'],
            'description': video['description']
        }), 200
    except Exception as e:
        logger.error(f"Video stream error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/video/<video_id>/play', methods=['GET'])
@require_auth
def play_video(video_id):
    try:
        # Verify playback token if provided
        playback_token = request.args.get('token')
        if playback_token:
            try:
                payload = jwt.decode(playback_token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
                if payload.get('video_id') != video_id:
                    return jsonify({'error': 'Invalid token for this video'}), 403
                youtube_id = payload.get('youtube_id')
            except jwt.InvalidTokenError:
                return jsonify({'error': 'Invalid playback token'}), 403
        else:
            # Fallback: get video directly (less secure, but works)
            video = db.videos.find_one({'_id': ObjectId(video_id), 'is_active': True})
            if not video:
                return jsonify({'error': 'Video not found'}), 404
            youtube_id = video['youtube_id']
        
        # Return embed-safe URL (not direct YouTube watch URL)
        # This abstracts the YouTube source
        embed_url = f"https://www.youtube.com/embed/{youtube_id}"
        
        # Track video watch (bonus feature)
        db.video_watches.insert_one({
            'user_id': ObjectId(request.user_id),
            'video_id': ObjectId(video_id),
            'watched_at': datetime.utcnow()
        })
        
        return jsonify({
            'embed_url': embed_url,
            'video_id': video_id
        }), 200
    except Exception as e:
        logger.error(f"Play video error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    init_database()
    app.run(debug=True, host='0.0.0.0', port=5000)

