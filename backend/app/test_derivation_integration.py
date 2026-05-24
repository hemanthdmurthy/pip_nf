import urllib.request
import urllib.parse
import json

def test_derivation():
    print("====================================================")
    print("RUNNING 20-PARAMETER DSA DERIVATION INTEGRATION TEST")
    print("====================================================")

    # 1. Login/Register Emma (Test Student)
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
            print("[+] Login Successful!")
            token = res_data["access_token"]
    except Exception as e:
        print("[*] Login failed, attempting signup...")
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
                print("[+] Signup Successful!")
        except Exception as signup_err:
            print("[-] Signup failed:", signup_err)
            
        # Re-attempt Login
        try:
            req = urllib.request.Request(login_url, data=data, method="POST")
            with urllib.request.urlopen(req) as response:
                res_data = json.loads(response.read().decode())
                print("[+] Login Successful on retry!")
                token = res_data["access_token"]
        except Exception as login_err:
            print("[-] Login failed on retry:", login_err)
            return

    if not token:
        print("[-] No auth token received.")
        return

    # 2. Get list of companies from Supabase to find Seagate
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    companies_url = "http://127.0.0.1:8000/api/v1/companies"
    target_company = "Seagate Technology Holdings plc"
    seagate_id = None
    try:
        req = urllib.request.Request(companies_url, headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req) as response:
            companies = json.loads(response.read().decode())
            print(f"[+] Loaded {len(companies)} live companies from Supabase!")
            for c in companies:
                if c["name"] == target_company:
                    seagate_id = c["id"]
                    print(f"[+] Found Target: {target_company} (ID: {seagate_id})")
                    break
    except Exception as e:
        print("[-] Failed to query companies list:", e)
        return

    if not seagate_id:
        print(f"[-] Target company '{target_company}' not found.")
        return

    # 3. Simulate Onboarding Profile Selection (Setting preferred target to Seagate)
    profile_url = "http://127.0.0.1:8000/api/v1/profiles"
    profile_data = json.dumps({
        "skill_level": "Beginner (Basic Syntax)",
        "prep_goal": "FAANG Placement Prep",
        "weekly_hours": 10,
        "preferred_companies": target_company
    }).encode("utf-8")
    
    try:
        req = urllib.request.Request(profile_url, data=profile_data, headers=headers, method="POST")
        with urllib.request.urlopen(req) as response:
            print("[+] Onboarding Profile updated with preferred target: Seagate!")
    except Exception as e:
        print("[*] Profile update returned:", e)

    # 4. Trigger readiness & scoring derivation endpoint for Seagate
    readiness_url = f"http://127.0.0.1:8000/api/v1/companies/{seagate_id}/readiness"
    try:
        req = urllib.request.Request(readiness_url, headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req) as response:
            readiness = json.loads(response.read().decode())
            print("\n====================================================")
            print("         DERIVED DSA INTELLIGENCE REPORT")
            print("====================================================")
            print(f"Company:         {target_company}")
            print(f"Readiness Score: {readiness.get('readiness_percentage')}%")
            print(f"Rigor Status:    {readiness.get('readiness_status')}")
            print(f"Priority Topics: {readiness.get('priority_topics')}")
            print("====================================================\n")
    except Exception as e:
        print("[-] Failed to fetch derived readiness insights:", e)

if __name__ == "__main__":
    test_derivation()
