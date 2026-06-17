import sys
import httpx
import argparse
import os

def get_result(task_id: str):
    print(f"Fetching result for task: {task_id}...\n")
    response = httpx.get(f"http://localhost:8000/api/v1/result/{task_id}")
    if response.status_code != 200:
        print(f"Failed to get result: {response.status_code}")
        print(response.text)
        return
        
    data = response.json()
    if "error" in data:
        print(f"Error: {data['error']}")
        return
        
    final_report = data.get("final_report")
    if not final_report:
        print("Final report not found in response.")
        return
        
    print("="*80)
    print(final_report)
    print("="*80 + "\n")
    
    # Save to file
    filename = f"report_{task_id}.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(final_report)
    print(f"Successfully saved full report to: {filename}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch the result of a research task.")
    parser.add_argument("task_id", help="The UUID of the completed task")
    args = parser.parse_args()
    get_result(args.task_id)
