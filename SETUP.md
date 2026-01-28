# Quick Setup Guide

## Backend Setup (5 minutes)

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file
echo "MONGODB_URI=mongodb://localhost:27017/" > .env
echo "JWT_SECRET=$(openssl rand -hex 32)" >> .env
echo "JWT_REFRESH_SECRET=$(openssl rand -hex 32)" >> .env

# Start MongoDB (if local)
# mongod

# Run server
python app.py
```

## Frontend Setup (10 minutes)

```bash
cd frontend
npm install

# Update API URL in src/services/api.ts
# For Android emulator: http://10.0.2.2:5000
# For iOS simulator: http://localhost:5000
# For physical device: http://YOUR_COMPUTER_IP:5000

# Run app
npm run android  # or npm run ios
```

## Testing the App

1. **Signup**: Create a new account
2. **Login**: Use your credentials
3. **Dashboard**: See 2 video tiles
4. **Play Video**: Tap a video to play
5. **Settings**: View profile and logout

## Troubleshooting

- **Backend not connecting**: Check MongoDB is running
- **Network error in app**: Update API_BASE_URL in api.ts
- **Module errors**: Run `npm install` again

