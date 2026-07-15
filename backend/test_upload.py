import os
import requests
import json
import time

BASE_URL = "http://localhost:8000"
FILE_PATH = r"C:\Users\tusha\Downloads\LLM_Guide_DE.pdf"

def run_tests():
    print(f"Checking if test file exists at: {FILE_PATH}")
    if not os.path.exists(FILE_PATH):
        print(f"Error: Test file not found at {FILE_PATH}!")
        return

    print("File found. Starting API tests...")
    
    # 1. Test POST /upload
    print("\n--- 1. Testing POST /upload ---")
    start_time = time.time()
    try:
        with open(FILE_PATH, "rb") as f:
            files = {"file": (os.path.basename(FILE_PATH), f, "application/pdf")}
            response = requests.post(f"{BASE_URL}/upload", files=files)
    except Exception as e:
        print(f"Failed to connect to backend server at {BASE_URL}: {e}")
        return

    print(f"Status Code: {response.status_code}")
    if response.status_code != 200:
        print("Upload failed:", response.text)
        return
        
    paper_data = response.json()
    paper_id = paper_data["id"]
    print(f"Paper processed and saved successfully. Assigned ID: {paper_id}")
    print(f"Title: {paper_data['title']}")
    print(f"Sections detected: {list(paper_data['sections'].keys())}")
    print(f"Processing time: {time.time() - start_time:.2f}s")

    # 2. Test POST /summarize
    print("\n--- 2. Testing POST /summarize (Zero Shot) ---")
    summary_payload = {"paper_id": paper_id, "prompt_strategy": "zero_shot"}
    response = requests.post(f"{BASE_URL}/summarize", json=summary_payload)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        summary_data = response.json()
        print("Short Summary:", summary_data["short_summary"])
        print(f"Response Time: {summary_data['response_time']:.2f}s")
    else:
        print("Summarization failed:", response.text)

    # 3. Test POST /extract-contributions
    print("\n--- 3. Testing POST /extract-contributions ---")
    contrib_payload = {"paper_id": paper_id}
    response = requests.post(f"{BASE_URL}/extract-contributions", json=contrib_payload)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        contrib_data = response.json()
        print("Problem Statement:", contrib_data["problem_statement"])
        print("Contributions count:", len(contrib_data["contributions"]))
    else:
        print("Contributions failed:", response.text)

    # 4. Test POST /generate-questions
    print("\n--- 4. Testing POST /generate-questions ---")
    q_payload = {"paper_id": paper_id}
    response = requests.post(f"{BASE_URL}/generate-questions", json=q_payload)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        q_data = response.json()
        print("Beginner Questions count:", len(q_data["beginner"]))
        print("Sample Question:", q_data["beginner"][0]["question"] if q_data["beginner"] else "None")
    else:
        print("Questions failed:", response.text)

    # 5. Test POST /ask (Custom QA)
    print("\n--- 5. Testing POST /ask ---")
    # Ask a custom question based on the guide name
    qa_payload = {"paper_id": paper_id, "question": "What is the main topic of the document?"}
    response = requests.post(f"{BASE_URL}/ask", json=qa_payload)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        qa_data = response.json()
        print("Answer:", qa_data["answer"])
        print("Cited Pages:", qa_data["pages"])
        print("Cited Sections:", qa_data["relevant_sections"])
    else:
        print("QA failed:", response.text)

if __name__ == "__main__":
    run_tests()
