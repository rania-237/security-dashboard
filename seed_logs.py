from datetime import datetime, timezone, timedelta
import random

from app import create_app, db
from app.models import User, LoginLog


app = create_app()


with app.app_context():

    # Get an existing user
    user = User.query.filter_by(username="admin").first()

    if not user:
        print("Error: admin user was not found.")
        print("Create the admin user first.")
        exit()

    now = datetime.now(timezone.utc)

    # Test login attempts
    test_logs = [

        # Successful logins
        {
            "username": "admin",
            "success": True,
            "ip": "192.168.1.10",
            "minutes_ago": 5
        },
        {
            "username": "admin",
            "success": True,
            "ip": "192.168.1.15",
            "minutes_ago": 15
        },
        {
            "username": "admin",
            "success": True,
            "ip": "10.0.0.25",
            "minutes_ago": 30
        },

        # Failed attempts
        {
            "username": "admin",
            "success": False,
            "ip": "192.168.1.50",
            "minutes_ago": 2
        },
        {
            "username": "admin",
            "success": False,
            "ip": "192.168.1.50",
            "minutes_ago": 3
        },
        {
            "username": "admin",
            "success": False,
            "ip": "192.168.1.50",
            "minutes_ago": 4
        },
        {
            "username": "admin",
            "success": False,
            "ip": "192.168.1.50",
            "minutes_ago": 5
        },
        {
            "username": "admin",
            "success": False,
            "ip": "192.168.1.50",
            "minutes_ago": 6
        },

        # Unknown usernames
        {
            "username": "unknown_user",
            "success": False,
            "ip": "203.0.113.25",
            "minutes_ago": 20
        },
        {
            "username": "test_user",
            "success": False,
            "ip": "203.0.113.25",
            "minutes_ago": 25
        },

        # Older activity
        {
            "username": "admin",
            "success": True,
            "ip": "192.168.1.10",
            "minutes_ago": 60
        },
        {
            "username": "admin",
            "success": False,
            "ip": "10.0.0.50",
            "minutes_ago": 90
        },
        {
            "username": "admin",
            "success": False,
            "ip": "10.0.0.50",
            "minutes_ago": 120
        },
        {
            "username": "admin",
            "success": True,
            "ip": "192.168.1.15",
            "minutes_ago": 180
        },

        # More suspicious activity
        {
            "username": "admin",
            "success": False,
            "ip": "198.51.100.20",
            "minutes_ago": 10
        },
        {
            "username": "admin",
            "success": False,
            "ip": "198.51.100.20",
            "minutes_ago": 11
        },
        {
            "username": "admin",
            "success": False,
            "ip": "198.51.100.20",
            "minutes_ago": 12
        },
    ]

    created = 0

    for item in test_logs:

        log = LoginLog(
            user_id=user.id if item["username"] == "admin" else None,
            username_attempted=item["username"],
            success=item["success"],
            ip_address=item["ip"],
            user_agent="Test Dataset - Security Dashboard",
            timestamp=now - timedelta(minutes=item["minutes_ago"])
        )

        db.session.add(log)
        created += 1

    db.session.commit()

    print()
    print("======================================")
    print("Test dataset created successfully!")
    print("======================================")
    print(f"Records added: {created}")
    print()