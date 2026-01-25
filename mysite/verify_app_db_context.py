
from app import app
from models import db, User, Requisition

print("Verifying SQLAlchemy access...")

try:
    with app.app_context():
        print("Querying users...")
        user_count = User.query.count()
        print(f"Users found: {user_count}")
        first_user = User.query.first()
        if first_user:
            print(f"First user: {first_user.username}, active={first_user.active}")
            
        print("Querying requisitions...")
        req_count = Requisition.query.count()
        print(f"Requisitions found: {req_count}")
        first_req = Requisition.query.first()
        if first_req:
            print(f"First req: {first_req.pn}, modified={first_req.last_modified_at}")
            
    print("SUCCESS: Database is readable by the application.")
except Exception as e:
    print(f"FAILURE: {e}")
