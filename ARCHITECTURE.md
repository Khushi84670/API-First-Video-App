# Architecture Decisions

## 🏗️ System Architecture

```
React Native App (Thin Client)
    ↓ HTTP/HTTPS
Flask Backend API
    ↓
MongoDB Database
    ↓
YouTube (Abstracted)
```

## 🔑 Key Design Decisions

### 1. Thin Client Architecture

**Decision**: All business logic resides in the Flask backend. The React Native app only:
- Makes API calls
- Stores JWT tokens
- Renders UI
- Sends user actions

**Rationale**: 
- Enforces separation of concerns
- Makes backend the single source of truth
- Easier to maintain and update business logic
- Better security (no logic exposed in client)

**Implementation**:
- No filtering, sorting, or data manipulation in React Native
- All data comes from `/dashboard` endpoint
- App is useless without backend (as required)

### 2. YouTube URL Abstraction

**Decision**: Implement playback token system (Option B from requirements)

**Flow**:
1. App requests `/video/<id>/stream` → Gets `playback_token`
2. App requests `/video/<id>/play?token=<playback_token>` → Gets `embed_url`
3. App uses embed URL in WebView (never sees raw YouTube URL)

**Rationale**:
- YouTube URLs never exposed to mobile app
- Tokens are time-limited (1 hour expiration)
- Can be revoked/invalidated if needed
- Allows future migration to different video sources

**Security Benefits**:
- Prevents direct YouTube URL access
- Token-based access control
- Can track video access
- Can implement additional checks

### 3. JWT Authentication with Refresh Tokens

**Decision**: Dual-token system (access + refresh)

**Implementation**:
- Access token: 1 hour expiration, used for API calls
- Refresh token: 7 days expiration, used to get new access tokens
- Automatic refresh on 401 errors via axios interceptor

**Rationale**:
- Better security (shorter-lived access tokens)
- Better UX (automatic token refresh)
- Industry standard approach
- Meets bonus requirements

### 4. Rate Limiting

**Decision**: Flask-Limiter on authentication endpoints

**Implementation**:
- 5 requests per minute on `/auth/signup` and `/auth/login`
- 200 requests per day, 50 per hour globally

**Rationale**:
- Prevents brute force attacks
- Protects against abuse
- Meets bonus requirements

### 5. Video Watch Tracking

**Decision**: Log video watches in MongoDB

**Implementation**:
- `video_watches` collection stores: user_id, video_id, watched_at
- Tracked when `/video/<id>/play` is called

**Rationale**:
- Analytics-ready
- Can show watch history
- Meets bonus requirements

## 📱 Mobile App Structure

### Navigation Flow
```
Login/Signup → Dashboard → Video Player
                    ↓
                Settings
```

### State Management
- **Auth Context**: Manages authentication state
- **AsyncStorage**: Stores JWT tokens securely
- **Axios Interceptors**: Handle token refresh automatically

### No Business Logic
- All API calls go through `api.ts` service
- No data filtering/sorting in components
- No hardcoded content
- All data from backend

## 🔒 Security Features

1. **Password Hashing**: bcrypt with salt
2. **JWT Tokens**: Signed with secret keys
3. **Token Expiration**: Time-limited tokens
4. **Rate Limiting**: Prevents abuse
5. **YouTube Abstraction**: No direct URL exposure
6. **CORS**: Configured for mobile app
7. **Input Validation**: Backend validates all inputs

## 🎥 Video System Details

### Backend Storage
```json
{
  "title": "Video Title",
  "description": "Description",
  "youtube_id": "abc123",
  "thumbnail_url": "https://...",
  "is_active": true
}
```

### Playback Flow
1. User taps video tile
2. App calls `/video/<id>/stream` with auth token
3. Backend returns `playback_token` (JWT signed)
4. App calls `/video/<id>/play?token=<playback_token>`
5. Backend validates token, returns `embed_url`
6. App loads embed URL in WebView
7. Video plays (YouTube controls via embed)

### Why This Works
- App never sees `youtube.com/watch?v=...` URLs
- Only sees embed URLs (which are safe)
- Token system allows revocation
- Can switch video sources without app changes

## 📊 Database Schema

### Users Collection
```javascript
{
  _id: ObjectId,
  name: String,
  email: String (unique),
  password_hash: String (bcrypt),
  created_at: DateTime
}
```

### Videos Collection
```javascript
{
  _id: ObjectId,
  title: String,
  description: String,
  youtube_id: String,
  thumbnail_url: String,
  is_active: Boolean,
  created_at: DateTime
}
```

### Video Watches Collection (Bonus)
```javascript
{
  _id: ObjectId,
  user_id: ObjectId,
  video_id: ObjectId,
  watched_at: DateTime
}
```

## 🚀 API Design Principles

1. **RESTful**: Standard HTTP methods and status codes
2. **Consistent**: All endpoints follow same patterns
3. **Secure**: All protected endpoints require auth
4. **Documented**: Clear endpoint purposes
5. **Error Handling**: Meaningful error messages

## 🎯 Requirements Compliance

✅ React Native thin client (no business logic)
✅ Flask backend with MongoDB
✅ JWT authentication
✅ YouTube abstraction (playback tokens)
✅ Dashboard with 2 videos
✅ Video player screen
✅ Settings screen
✅ Password hashing
✅ Rate limiting
✅ Refresh tokens
✅ Logging
✅ Watch tracking

## 🔮 Future Enhancements

- Token blacklist for logout
- Video categories/tags
- User watch history
- Video recommendations
- Comments system
- Video upload (non-YouTube)
- Push notifications
- Offline video caching

