#!/bin/bash

# Generate .env file for backend
echo "Generating .env file..."

# Generate random secrets
JWT_SECRET=$(openssl rand -hex 32)
JWT_REFRESH_SECRET=$(openssl rand -hex 32)

# Create .env file
cat > .env << EOF
MONGODB_URI=mongodb://localhost:27017/
JWT_SECRET=$JWT_SECRET
JWT_REFRESH_SECRET=$JWT_REFRESH_SECRET
EOF

echo ".env file created successfully!"
echo "MongoDB URI: mongodb://localhost:27017/"
echo "JWT secrets generated (random)"

