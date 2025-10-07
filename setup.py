#!/usr/bin/env python3
"""
Prosera AI Chatbot Setup Script
Automated setup for the Prosera AI chatbot system
"""

import os
import sys
import subprocess
import secrets
from pathlib import Path

def run_command(command, description):
    """Run a shell command with error handling"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ Error in {description}: {e}")
        print(f"Error output: {e.stderr}")
        return None

def create_env_file():
    """Create .env file from template"""
    env_example = Path('.env.example')
    env_file = Path('.env')
    
    if env_file.exists():
        print("📄 .env file already exists, skipping creation")
        return
    
    if not env_example.exists():
        print("❌ .env.example file not found")
        return
    
    # Generate Django secret key
    secret_key = secrets.token_urlsafe(50)
    
    # Read template and replace placeholders
    with open(env_example, 'r') as f:
        content = f.read()
    
    # Replace placeholders
    content = content.replace('your_django_secret_key_here', secret_key)
    
    # Write to .env file
    with open(env_file, 'w') as f:
        f.write(content)
    
    print("✅ Created .env file with generated secret key")
    print("⚠️  Please update OPENROUTER_API_KEY and PROSERA_API_TOKEN in .env file")

def setup_database():
    """Setup Django database"""
    print("🔄 Setting up database...")
    
    # Make migrations
    if run_command("python manage.py makemigrations", "Creating migrations"):
        # Apply migrations
        run_command("python manage.py migrate", "Applying migrations")
    
def create_superuser():
    """Create Django superuser"""
    response = input("📝 Do you want to create a superuser? (y/n): ").lower().strip()
    if response == 'y':
        run_command("python manage.py createsuperuser", "Creating superuser")

def install_dependencies():
    """Install Python dependencies"""
    if run_command("pip install -r requirements.txt", "Installing dependencies"):
        print("✅ All dependencies installed successfully")
    else:
        print("❌ Failed to install dependencies")
        return False
    return True

def check_redis():
    """Check if Redis is available"""
    result = run_command("redis-cli ping", "Checking Redis connection")
    if result and "PONG" in result:
        print("✅ Redis is running and accessible")
        return True
    else:
        print("⚠️  Redis is not running. Please install and start Redis:")
        print("   macOS: brew install redis && brew services start redis")
        print("   Ubuntu: sudo apt install redis-server && sudo systemctl start redis")
        return False

def sync_initial_data():
    """Sync initial data from Prosera API"""
    response = input("📊 Do you want to sync initial data from Prosera API? (y/n): ").lower().strip()
    if response == 'y':
        enterprise_id = input("🏢 Enter enterprise ID (default: 1): ").strip() or "1"
        run_command(f"python manage.py sync_prosera_data --enterprise-id {enterprise_id}", 
                   f"Syncing data for enterprise {enterprise_id}")
        
        # Generate insights
        run_command("python manage.py generate_insights --days 30", 
                   "Generating initial insights")

def main():
    """Main setup function"""
    print("🚀 Prosera AI Chatbot Setup")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not Path('manage.py').exists():
        print("❌ manage.py not found. Please run this script from the project root directory.")
        sys.exit(1)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    print("✅ Python version check passed")
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Setup failed due to dependency installation issues")
        sys.exit(1)
    
    # Create .env file
    create_env_file()
    
    # Check Redis
    redis_available = check_redis()
    
    # Setup database
    setup_database()
    
    # Create superuser
    create_superuser()
    
    # Sync initial data
    sync_initial_data()
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Update your .env file with:")
    print("   - OPENROUTER_API_KEY (get from https://openrouter.ai/keys)")
    print("   - PROSERA_API_TOKEN (your Prosera API bearer token)")
    
    if not redis_available:
        print("2. Install and start Redis for caching")
    
    print("3. Run the development server:")
    print("   python manage.py runserver")
    print("4. Visit http://127.0.0.1:8000 to use the chatbot")
    
    print("\n📚 For more information, see README.md")

if __name__ == "__main__":
    main()
