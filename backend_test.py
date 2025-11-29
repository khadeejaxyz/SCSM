import requests
import sys
import json
from datetime import datetime

class MunicipalComplaintAPITester:
    def __init__(self, base_url="https://city-fix-center.preview.emergentagent.com"):
        self.base_url = base_url
        self.citizen_token = None
        self.admin_token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.complaint_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, token=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        if token:
            headers['Authorization'] = f'Bearer {token}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PATCH':
                response = requests.patch(url, json=data, headers=headers, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    return success, response.json()
                except:
                    return success, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    print(f"   Response: {response.text}")
                except:
                    pass
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_citizen_registration(self):
        """Test citizen registration"""
        test_user = f"testuser_{datetime.now().strftime('%H%M%S')}"
        success, response = self.run_test(
            "Citizen Registration",
            "POST",
            "auth/register",
            200,
            data={
                "username": test_user,
                "password": "password123",
                "role": "citizen",
                "email": f"{test_user}@example.com"
            }
        )
        if success and 'access_token' in response:
            self.citizen_token = response['access_token']
            print(f"   Registered citizen: {test_user}")
            return True
        return False

    def test_admin_registration(self):
        """Test admin registration"""
        test_admin = f"admin_{datetime.now().strftime('%H%M%S')}"
        success, response = self.run_test(
            "Admin Registration",
            "POST",
            "auth/register",
            200,
            data={
                "username": test_admin,
                "password": "adminpass123",
                "role": "admin",
                "email": f"{test_admin}@road.gov",
                "department": "Road",
                "team": "Asphalt Team"
            }
        )
        if success and 'access_token' in response:
            self.admin_token = response['access_token']
            print(f"   Registered admin: {test_admin}")
            return True
        return False

    def test_citizen_login(self):
        """Test citizen login with predefined credentials"""
        success, response = self.run_test(
            "Citizen Login",
            "POST",
            "auth/login/citizen",
            200,
            data={
                "username": "testuser",
                "password": "password123"
            }
        )
        if success and 'access_token' in response:
            self.citizen_token = response['access_token']
            return True
        return False

    def test_admin_login(self):
        """Test admin login with predefined credentials"""
        success, response = self.run_test(
            "Admin Login",
            "POST",
            "auth/login/admin",
            200,
            data={
                "email": "admin@road.gov",
                "password": "adminpass123"
            }
        )
        if success and 'access_token' in response:
            self.admin_token = response['access_token']
            return True
        return False

    def test_create_complaint(self):
        """Test complaint creation with dummy base64 image"""
        # Dummy base64 image string (1x1 pixel PNG)
        dummy_base64 = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
        
        success, response = self.run_test(
            "Create Complaint",
            "POST",
            "complaints",
            200,
            data={
                "description": "Large pothole on Main Street causing traffic issues",
                "location": "Main Street near City Hall",
                "image_base64": dummy_base64
            },
            token=self.citizen_token
        )
        if success and 'id' in response:
            self.complaint_id = response['id']
            print(f"   Created complaint ID: {self.complaint_id}")
            return True
        return False

    def test_get_complaints_citizen(self):
        """Test getting complaints as citizen"""
        success, response = self.run_test(
            "Get Complaints (Citizen)",
            "GET",
            "complaints",
            200,
            token=self.citizen_token
        )
        if success:
            print(f"   Found {len(response)} complaints for citizen")
            return True
        return False

    def test_get_complaints_admin(self):
        """Test getting complaints as admin"""
        success, response = self.run_test(
            "Get Complaints (Admin)",
            "GET",
            "complaints",
            200,
            token=self.admin_token
        )
        if success:
            print(f"   Found {len(response)} complaints for admin")
            return True
        return False

    def test_update_complaint_status(self):
        """Test updating complaint status as admin"""
        if not self.complaint_id:
            print("❌ No complaint ID available for status update test")
            return False
            
        success, response = self.run_test(
            "Update Complaint Status",
            "PATCH",
            f"complaints/{self.complaint_id}",
            200,
            data={
                "status": "In Progress"
            },
            token=self.admin_token
        )
        return success

    def test_chatbot_query(self):
        """Test chatbot functionality"""
        success, response = self.run_test(
            "Chatbot Query - Department Info",
            "POST",
            "chatbot/query",
            200,
            data={
                "message": "What departments handle complaints?"
            },
            token=self.citizen_token
        )
        if success and 'response' in response:
            print(f"   Chatbot response: {response['response'][:50]}...")
            return True
        return False

    def test_chatbot_status_query(self):
        """Test chatbot status query"""
        if not self.complaint_id:
            print("❌ No complaint ID available for chatbot status test")
            return False
            
        success, response = self.run_test(
            "Chatbot Query - Status Check",
            "POST",
            "chatbot/query",
            200,
            data={
                "message": "What is the status of my complaint?",
                "complaint_id": self.complaint_id
            },
            token=self.citizen_token
        )
        if success and 'response' in response:
            print(f"   Chatbot status response: {response['response'][:50]}...")
            return True
        return False

def main():
    print("🏛️  Municipal Complaint Management System API Testing")
    print("=" * 60)
    
    tester = MunicipalComplaintAPITester()
    
    # Test sequence
    tests = [
        ("Citizen Registration", tester.test_citizen_registration),
        ("Admin Registration", tester.test_admin_registration),
        ("Citizen Login (Fallback)", tester.test_citizen_login),
        ("Admin Login (Fallback)", tester.test_admin_login),
        ("Create Complaint", tester.test_create_complaint),
        ("Get Complaints (Citizen)", tester.test_get_complaints_citizen),
        ("Get Complaints (Admin)", tester.test_get_complaints_admin),
        ("Update Complaint Status", tester.test_update_complaint_status),
        ("Chatbot Query", tester.test_chatbot_query),
        ("Chatbot Status Query", tester.test_chatbot_status_query),
    ]
    
    failed_tests = []
    
    for test_name, test_func in tests:
        try:
            if not test_func():
                failed_tests.append(test_name)
        except Exception as e:
            print(f"❌ {test_name} - Exception: {str(e)}")
            failed_tests.append(test_name)
    
    # Print results
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} passed")
    
    if failed_tests:
        print(f"\n❌ Failed Tests:")
        for test in failed_tests:
            print(f"   - {test}")
    else:
        print("\n✅ All tests passed!")
    
    return 0 if len(failed_tests) == 0 else 1

if __name__ == "__main__":
    sys.exit(main())