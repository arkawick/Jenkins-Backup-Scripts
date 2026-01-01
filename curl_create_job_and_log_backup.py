import os
import json
import subprocess
 
JENKINS_URL = "http://localhost:8080"
JENKINS_USER = "Arka"
JENKINS_TOKEN = "11191850d2244bcd31cab7d2e07e21f8f5"
OUTPUT_DIR = "abc_curl_jenkins_backup"
 
def run_curl_command(command):
    result = subprocess.run(command, capture_output=True, text=True, shell=True)
    return result.stdout.strip(), result.stderr.strip()
 
def format_jenkins_path(folder_name):
    # Format folder structure correctly for Jenkins API (adds `/job/` between levels)
    return "/job/".join(folder_name.split("/"))
 
def get_jobs_in_folder(folder_name=""):
    # Fetch the list of jobs inside a folder using the Jenkins API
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
    # Check if a config.xml file belongs to a folder
    with open(config_path, "r") as f:
        first_two_lines = [f.readline().strip(), f.readline().strip()]
    return any("<com.cloudbees.hudson.plugins.folder.Folder" in line for line in first_two_lines)
 
def download_job_config(job_name, jenkins_parent_path="", local_parent_path=""):
    # Download job config and recursively fetch sub-jobs if it's a folder
    jenkins_job_path = f"{jenkins_parent_path}/{job_name}" if jenkins_parent_path else job_name
    local_job_path = os.path.join(local_parent_path, job_name)
 
    os.makedirs(os.path.join(OUTPUT_DIR, local_job_path), exist_ok=True)
    config_path = os.path.join(OUTPUT_DIR, local_job_path, "config.xml")
    
    url = f"{JENKINS_URL}/job/{format_jenkins_path(jenkins_job_path)}/config.xml"
    command = f'curl -s -u {JENKINS_USER}:{JENKINS_TOKEN} "{url}" -o "{config_path}"'
    run_curl_command(command)
 
    if os.path.exists(config_path) and is_folder(config_path):
        print(f"Folder detected: {jenkins_job_path} - Fetching sub-jobs...")
        sub_jobs = get_jobs_in_folder(jenkins_job_path)
        for sub_job in sub_jobs:
            download_job_config(sub_job, jenkins_job_path, local_job_path)  # Recursive call
    else:
        print(f"Saved job: {config_path}")
        download_build_logs(jenkins_job_path, local_job_path)  # Fetch logs
 
def format_jenkins_job_name(job_name):
    # Ensure correct formatting of job names for Jenkins API
    return job_name.replace("/", "/job/")
 
def get_build_numbers(job_name):
    # Fetch all build numbers for a job
    formatted_job_name = format_jenkins_job_name(job_name)
    # curl_cmd = [
    #     "curl", "-u", f"{JENKINS_USER}:{JENKINS_TOKEN}", "-sg",
    #     f"{JENKINS_URL}/job/{formatted_job_name}/api/json?tree=allBuilds[number]"
    # ]
    curl_cmd = [
        "curl", "-u", f"{JENKINS_USER}:{JENKINS_TOKEN}", "-sg",
        f"{JENKINS_URL}/job/{formatted_job_name}/api/json?tree=allBuilds[number]{{0,3}}"
    ] # only last 3 build logs
    stdout, stderr = run_curl_command(" ".join(curl_cmd))
 
    try:
        builds = json.loads(stdout).get("allBuilds", [])
        return [build["number"] for build in builds]
    except json.JSONDecodeError:
        print(f"Failed to fetch builds for {job_name}")
        return []
 
def download_build_logs(job_name, job_path):
    # Download console logs for all builds of a job
    formatted_job_name = format_jenkins_job_name(job_name)
    build_numbers = get_build_numbers(job_name)
 
    for build_num in build_numbers:
        log_path = os.path.join(OUTPUT_DIR, job_path, f"build_{build_num}.log")
        log_url = f"{JENKINS_URL}/job/{formatted_job_name}/{build_num}/consoleText"
 
        print(f"Downloading log for {job_name} - Build {build_num}")
        with open(log_path, "w") as log_file:
            subprocess.run(["curl", "-u", f"{JENKINS_USER}:{JENKINS_TOKEN}", "-s", log_url], stdout=log_file)
 
if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    jobs = get_jobs_in_folder()
    for job in jobs:
        download_job_config(job)