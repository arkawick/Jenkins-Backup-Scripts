import os
import json
import subprocess
 
JENKINS_URL = "http://localhost:8080"
JENKINS_USER = "Arka"
JENKINS_TOKEN = "11191850d2244bcd31cab7d2e07e21f8f5"
OUTPUT_DIR = "curl_jenkins_backup"
 
def run_curl_command(command):
    """Execute a curl command and return the output."""
    result = subprocess.run(command, capture_output=True, text=True, shell=True)
    return result.stdout.strip(), result.stderr.strip()
 
def format_jenkins_path(folder_name):
    """Convert folder structure to Jenkins API path (with correct `/job/` format)."""
    return "/job/".join(folder_name.split("/"))
 
def get_jobs_in_folder(folder_name=""):
    """Fetch the list of jobs inside a folder using the Jenkins API."""
    api_path = format_jenkins_path(folder_name) if folder_name else ""
    url = f"{JENKINS_URL}/job/{api_path}/api/json" if api_path else f"{JENKINS_URL}/api/json"
    
    command = f'curl -s -u {JENKINS_USER}:{JENKINS_TOKEN} "{url}"'
    stdout, stderr = run_curl_command(command)
    
    if not stdout:
        print(f"Warning: No response from Jenkins for {folder_name}. Skipping...")
        return []
 
    try:
        jobs_data = json.loads(stdout)
        return [job["name"] for job in jobs_data.get("jobs", [])]
    except json.JSONDecodeError:
        print(f"Error: Failed to parse JSON response for {folder_name}.\nResponse: {stdout}")
        return []
 
def is_folder(config_path):
    """Check if a config.xml file belongs to a folder."""
    with open(config_path, "r") as f:
        first_two_lines = [f.readline().strip(), f.readline().strip()]
    return any("<com.cloudbees.hudson.plugins.folder.Folder" in line for line in first_two_lines)
 
def download_job_config(job_name, jenkins_parent_path="", local_parent_path=""):
    """Download job config and recurse into folders properly."""
    jenkins_job_path = f"{jenkins_parent_path}/{job_name}" if jenkins_parent_path else job_name
    local_job_path = os.path.join(local_parent_path, job_name)
 
    os.makedirs(os.path.join(OUTPUT_DIR, local_job_path), exist_ok=True)
    config_path = os.path.join(OUTPUT_DIR, local_job_path, "config.xml")
    
    url = f"{JENKINS_URL}/job/{format_jenkins_path(jenkins_job_path)}/config.xml"
    command = f'curl -s -u {JENKINS_USER}:{JENKINS_TOKEN} "{url}" -o "{config_path}"'
    run_curl_command(command)
 
    if os.path.exists(config_path) and is_folder(config_path):
        print(f"📁 Folder detected: {jenkins_job_path} - Fetching sub-jobs...")
        sub_jobs = get_jobs_in_folder(jenkins_job_path)
        for sub_job in sub_jobs:
            download_job_config(sub_job, jenkins_job_path, local_job_path)  # Recursive call
    else:
        print(f"✔📄 Saved job: {config_path}")
 
if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    jobs = get_jobs_in_folder()
    for job in jobs:
        download_job_config(job)