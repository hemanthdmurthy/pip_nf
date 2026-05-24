import urllib.request
import urllib.parse
import json

def test():
    # Login Emma
    login_url = "http://127.0.0.1:8000/api/v1/auth/login"
    data = urllib.parse.urlencode({
        "username": "student.emma@placementintelportal.com",
        "password": "emmaPassword123"
    }).encode("utf-8")
    
    token = None
    try:
        req = urllib.request.Request(login_url, data=data, method="POST")
        with urllib.request.urlopen(req) as response:
            res_data = json.loads(response.read().decode())
            print("Login Successful!")
            token = res_data["access_token"]
    except Exception as e:
        print("Login failed, attempting signup...")
        # Signup
        signup_url = "http://127.0.0.1:8000/api/v1/users"
        signup_data = json.dumps({
            "email": "student.emma@placementintelportal.com",
            "password": "emmaPassword123"
        }).encode("utf-8")
        req = urllib.request.Request(
            signup_url, 
            data=signup_data, 
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        try:
            with urllib.request.urlopen(req) as response:
                print("Signup Successful!")
        except Exception as signup_err:
            print("Signup failed:", signup_err)
            
        # Re-attempt Login
        try:
            req = urllib.request.Request(login_url, data=data, method="POST")
            with urllib.request.urlopen(req) as response:
                res_data = json.loads(response.read().decode())
                print("Login Successful on retry!")
                token = res_data["access_token"]
        except Exception as login_err:
            print("Login failed on retry:", login_err)
            return

    if not token:
        print("No auth token received.")
        return

    # Create Emma's student profile if it doesn't exist
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    profile_url = "http://127.0.0.1:8000/api/v1/profiles"
    profile_data = json.dumps({
        "skill_level": "Intermediate",
        "prep_goal": "FAANG Placement Prep",
        "weekly_hours": 10,
        "preferred_companies": "Google,Meta,Amazon"
    }).encode("utf-8")
    try:
        req = urllib.request.Request(profile_url, data=profile_data, headers=headers, method="POST")
        with urllib.request.urlopen(req) as response:
            print("Onboarding Profile provisioned successfully!")
    except Exception as e:
        print("Profile already existed or failed:", e)

    # Get companies
    companies_url = "http://127.0.0.1:8000/api/v1/companies"
    try:
        req = urllib.request.Request(companies_url, headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req) as response:
            companies = json.loads(response.read().decode())
            print(f"Retrieved {len(companies)} seeded companies successfully!")
    except Exception as e:
        print("Failed to get companies:", e)
        return

    # Get readiness
    for c in companies:
        cid = c["id"]
        readiness_url = f"http://127.0.0.1:8000/api/v1/companies/{cid}/readiness"
        try:
            req = urllib.request.Request(readiness_url, headers={"Authorization": f"Bearer {token}"})
            with urllib.request.urlopen(req) as response:
                readiness = json.loads(response.read().decode())
                print(f"\nReadiness details for {c['name']}:")
                print("Percentage:", readiness["readiness_percentage"])
                print("Status:", readiness["readiness_status"])
                print("Priority Topics:", readiness["priority_topics"])
        except Exception as e:
            print(f"Failed to get readiness for {c['name']}:", e)

if __name__ == "__main__":
    test()
