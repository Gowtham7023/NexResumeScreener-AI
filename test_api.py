import requests
import os

BASE_URL = 'http://127.0.0.1:5000'

def run_tests():
    print("--- Starting Tests ---")
    
    # 1. ping (should fail without token)
    res = requests.get(f"{BASE_URL}/api/ping")
    print("Ping without token:", res.status_code)
    
    # 2. Register
    reg_data = {
        'username': 'testuser1',
        'email': 'testuser1@demo.com',
        'password': 'password123'
    }
    res = requests.post(f"{BASE_URL}/auth/register", json=reg_data)
    print("Register:", res.status_code, res.json() if res.status_code == 201 else res.text)
    
    # 3. Login
    login_data = {
        'username': 'testuser1',
        'password': 'password123'
    }
    res = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print("Login:", res.status_code)
    
    if res.status_code != 200:
        print("Login failed, stopping tests.")
        return
        
    token = res.json().get('token')
    headers = {'Authorization': f'Bearer {token}'}
    
    # 4. Upload
    print("Uploading file...")
    sample_dir = os.path.join(os.path.dirname(__file__), 'sample_data')
    resume_path = os.path.join(sample_dir, 'test_resume.txt')
    jd_path = os.path.join(sample_dir, 'job_description.txt')
    
    with open(jd_path, 'r', encoding='utf-8') as f:
        jd_text = f.read()
        
    with open(resume_path, 'rb') as f:
        files = {'resume': ('test_resume.txt', f, 'text/plain')}
        data = {
            'job_title': 'Senior Full Stack Developer',
            'job_description': jd_text
        }
        res = requests.post(f"{BASE_URL}/api/upload", headers=headers, files=files, data=data)
        print("Upload:", res.status_code)
        
        if res.status_code == 200:
            resp_data = res.json()
            resume_id = resp_data.get('resume_id')
            print("Resume analysis result:", resp_data.get('results'))
            
            # 5. Get History
            hist_res = requests.get(f"{BASE_URL}/api/history", headers=headers)
            print("History:", hist_res.status_code, len(hist_res.json()), "items")
            
            # 6. Get Results
            res_res = requests.get(f"{BASE_URL}/api/results/{resume_id}", headers=headers)
            print("Results Fetch:", res_res.status_code, res_res.json().get('ats_score'))
        else:
            print("Upload failed:", res.text)

if __name__ == '__main__':
    run_tests()
