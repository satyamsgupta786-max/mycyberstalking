from week_14_15_complete_demo import CompleteDemoApplication
from database_manager import DatabaseManager
import os

def verify_migration():
    print("Verifying database migration...")
    
    # Clean up any existing db for a fresh test
    if os.path.exists("demo_app.db"):
        os.remove("demo_app.db")
        print("Removed existing database for fresh start.")
    
    # Initialize app (this should trigger DB creation and seeding)
    app = CompleteDemoApplication()
    print("Application initialized.")
    
    # Check if DB file exists
    if not os.path.exists("demo_app.db"):
        print("FAIL: Database file not created.")
        return
    print("PASS: Database file created.")
    
    # Direct DB verification
    db_manager = DatabaseManager()
    users = db_manager.get_all_users()
    
    # We expect at least 'alex' and 'admin'
    usernames = [u.get('username') for u in users.values()]
    expected_usernames = ['alex', 'admin']
    
    for uname in expected_usernames:
        if uname in usernames:
            print(f"PASS: User '{uname}' found.")
        else:
            print(f"FAIL: User '{uname}' not found.")
            
    # Verify persistence by re-instantiating
    print("\nVerifying persistence...")
    db_manager.add_user('student_new', {'name': 'New Student', 'profile': 'Test'})
    
    db_manager_2 = DatabaseManager()
    users_2 = db_manager_2.get_all_users()
    
    if 'student_new' in users_2:
        print("PASS: New user persisted.")
    else:
        print("FAIL: New user did not persist.")

if __name__ == "__main__":
    verify_migration()
