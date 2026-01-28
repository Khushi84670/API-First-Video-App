# Flask Backend API

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file from `.env.example`:
```bash
cp .env.example .env
```

3. Update `.env` with your MongoDB URI and JWT secrets.

4. Make sure MongoDB is running:
```bash
# If using local MongoDB
mongod

# Or use MongoDB Atlas connection string in .env
```

5. Run the Flask server:
```bash
python app.py
```

The server will run on `http://localhost:5000`

## API Endpoints

### Authentication
- `POST /auth/signup` - Register new user
- `POST /auth/login` - Login user
- `GET /auth/me` - Get current user profile (requires auth)
- `POST /auth/refresh` - Refresh access token
- `POST /auth/logout` - Logout (requires auth)

### Videos
- `GET /dashboard` - Get 2 videos for dashboard (requires auth)
- `GET /video/<id>/stream` - Get playback token for video (requires auth)
- `GET /video/<id>/play?token=<playback_token>` - Get embed URL for video (requires auth)

## Security Features

- JWT authentication with access and refresh tokens
- Password hashing with bcrypt
- Rate limiting on auth endpoints
- YouTube URLs abstracted through tokens
- Playback tokens with expiration

