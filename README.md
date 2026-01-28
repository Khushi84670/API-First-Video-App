# API-First Video App

A React Native mobile app with a Flask backend that demonstrates API-first architecture, JWT authentication, and YouTube video abstraction.

## 🏗️ Architecture

```
React Native App → Flask API → MongoDB
                         ↓
                    YouTube (hidden)
```

The mobile app acts as a **thin client** with no business logic. All logic resides in the Flask backend.

## 📁 Project Structure

```
aasignment/
├── backend/           # Flask API server
│   ├── app.py        # Main Flask application
│   ├── requirements.txt
│   └── README.md
├── frontend/         # React Native mobile app
│   ├── src/
│   │   ├── screens/  # App screens
│   │   ├── services/ # API service
│   │   └── context/  # Auth context
│   ├── App.tsx
│   └── package.json
└── README.md
```

## 🚀 Setup Instructions

### Prerequisites

- Python 3.8+
- Node.js 18+
- MongoDB (local or Atlas)
- React Native development environment (Android Studio / Xcode)

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file:
```bash
cp .env.example .env
```

5. Edit `.env` with your configuration:
```
MONGODB_URI=mongodb://localhost:27017/
JWT_SECRET=your-secret-key-change-in-production
JWT_REFRESH_SECRET=your-refresh-secret-key-change-in-production
```

6. Start MongoDB (if using local):
```bash
mongod
```

7. Run the Flask server:
```bash
python app.py
```

The backend will run on `http://localhost:5000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. For iOS (macOS only):
```bash
cd ios && pod install && cd ..
```

4. Update API URL in `src/services/api.ts`:
```typescript
const API_BASE_URL = 'http://YOUR_BACKEND_IP:5000';
// For Android emulator, use: http://10.0.2.2:5000
// For iOS simulator, use: http://localhost:5000
// For physical device, use your computer's IP address
```

5. Run the app:
```bash
# Android
npm run android

# iOS
npm run ios
```

## 🔐 Authentication Flow

1. **Signup/Login**: User registers or logs in
2. **JWT Storage**: Access and refresh tokens stored securely in AsyncStorage
3. **API Requests**: Token automatically attached to requests via axios interceptor
4. **Token Refresh**: Automatic refresh on 401 errors
5. **Logout**: Clears stored tokens

## 🎥 Video System

The app **never directly uses YouTube URLs**. Instead:

1. App requests `/video/<id>/stream` to get a playback token
2. App uses token to request `/video/<id>/play?token=...`
3. Backend returns an embed-safe URL
4. Video plays through WebView with YouTube embed

This abstracts YouTube completely from the mobile app.

## 📱 App Screens

### 1. Authentication
- **Signup**: Name, Email, Password
- **Login**: Email, Password
- JWT stored on successful auth

### 2. Dashboard
- Shows 2 video tiles from backend
- Each tile: Thumbnail, Title, Description
- Tap to play video

### 3. Video Player
- Plays video via WebView
- YouTube embed (URL never exposed to app)
- Back navigation

### 4. Settings
- Display user name and email
- Logout button

## 🔒 Security Features

- ✅ JWT authentication with access & refresh tokens
- ✅ Password hashing with bcrypt
- ✅ Rate limiting on auth endpoints (5 requests/minute)
- ✅ YouTube URL abstraction
- ✅ Playback tokens with expiration
- ✅ Token refresh mechanism
- ✅ Secure token storage (AsyncStorage)

## ⭐ Bonus Features Implemented

- ✅ Refresh tokens
- ✅ Token expiry handling
- ✅ Rate limiting on login
- ✅ Basic logging
- ✅ Video watch tracking endpoint
- ✅ Pagination-ready dashboard (limit 2)

## 🧪 API Endpoints

### Authentication
- `POST /auth/signup` - Register user
- `POST /auth/login` - Login user
- `GET /auth/me` - Get current user (requires auth)
- `POST /auth/refresh` - Refresh access token
- `POST /auth/logout` - Logout (requires auth)

### Videos
- `GET /dashboard` - Get 2 videos (requires auth)
- `GET /video/<id>/stream` - Get playback token (requires auth)
- `GET /video/<id>/play?token=...` - Get embed URL (requires auth)

## 📝 Environment Variables

### Backend (.env)
```
MONGODB_URI=mongodb://localhost:27017/
JWT_SECRET=your-secret-key
JWT_REFRESH_SECRET=your-refresh-secret-key
```

## 🐛 Troubleshooting

### Backend Issues
- **MongoDB connection error**: Ensure MongoDB is running or check connection string
- **Port already in use**: Change port in `app.py` or kill existing process

### Frontend Issues
- **Network request failed**: Update `API_BASE_URL` in `api.ts` with correct IP
- **Module not found**: Run `npm install` again
- **Android emulator**: Use `http://10.0.2.2:5000` for localhost

## 📦 Dependencies

### Backend
- Flask 3.0.0
- PyMongo 4.6.0
- bcrypt 4.1.2
- PyJWT 2.8.0
- Flask-CORS 4.0.0
- Flask-Limiter 3.5.0

### Frontend
- React Native 0.73.0
- React Navigation 6.x
- AsyncStorage
- Axios
- React Native WebView
- React Native Video

## 🎯 Key Design Decisions

1. **Thin Client**: All business logic in backend
2. **YouTube Abstraction**: Playback tokens hide YouTube URLs
3. **JWT with Refresh**: Secure token management
4. **Rate Limiting**: Prevent abuse
5. **Watch Tracking**: Analytics-ready endpoint

## 📄 License

This project is created for assignment purposes.

