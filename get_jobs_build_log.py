import os
import subprocess
import json
 
JENKINS_URL = "http://localhost:8080/"
JENKINS_USER = "Arka"
JENKINS_TOKEN = "11191850d2244bcd31cab7d2e07e21f8f5"
JENKINS_CLI = "jenkins-cli.jar"
OUTPUT_DIR = "abc_jenkins_backup"
 
 
def run_command(command):
    """Run a shell command and return the output."""
    result = subprocess.run(command, capture_output=True, text=True)
    return result.stdout.strip()
 
 
def get_jobs_in_folder(folder_name=""):
    """Get all jobs inside a folder."""
    command = ["java", "-jar", JENKINS_CLI, "-s", JENKINS_URL, "-auth", f"{JENKINS_USER}:{JENKINS_TOKEN}"]
    command += ["list-jobs"] if not folder_name else ["list-jobs", folder_name]
    jobs_output = run_command(command)
    return jobs_output.split("\n") if jobs_output else []
 
 
def is_folder(config_path):
    """Check if the config.xml file belongs to a folder."""
    with open(config_path, "r") as f:
        first_two_lines = [f.readline().strip(), f.readline().strip()]
    return any("<com.cloudbees.hudson.plugins.folder.Folder" in line for line in first_two_lines)
 
 
def download_job_config(job_name, parent_path=""):
    """Download job config.xml and save it while maintaining the correct structure."""
    job_path = os.path.join(parent_path, job_name)
    os.makedirs(os.path.join(OUTPUT_DIR, job_path), exist_ok=True)
 
    config_path = os.path.join(OUTPUT_DIR, job_path, "config.xml")
    job_full_name = f"{parent_path}/{job_name}" if parent_path else job_name
 
    with open(config_path, "w") as f:
        subprocess.run(
            ["java", "-jar", JENKINS_CLI, "-s", JENKINS_URL, "-auth", f"{JENKINS_USER}:{JENKINS_TOKEN}", "get-job", job_full_name],
            stdout=f
        )
 
    if is_folder(config_path):
        print(f"Folder detected: {job_full_name}, creating sub-directory and fetching sub-jobs...")
        sub_jobs = get_jobs_in_folder(job_full_name)
        for sub_job in sub_jobs:
            download_job_config(sub_job, job_full_name)
    else:
        print(f"Saved job: {config_path}")
        download_build_logs(job_full_name, job_path)
 
def format_jenkins_job_name(job_name):
    """Format job name to handle nested folders in Jenkins."""
    return job_name.replace("/", "/job/")  # Fix folder structure in URLs

# def get_build_numbers(job_name):
#     """Fetch the build numbers of a given job."""
#     curl_cmd = [
#         "curl", "-u", f"{JENKINS_USER}:{JENKINS_TOKEN}", "-sg",
#         f"{JENKINS_URL}job/{job_name}/api/json?tree=allBuilds[number,url]"
#     ]
#     output = run_command(curl_cmd)
#     # print(output)
#     try:
#         builds = json.loads(output).get("allBuilds", [])
#         return [build["number"] for build in builds]
#     except json.JSONDecodeError:
#         print(f"Failed to fetch builds for {job_name}")
#         return []

def get_build_numbers(job_name):
    """Fetch the build numbers of a given job."""
    formatted_job_name = format_jenkins_job_name(job_name)
    curl_cmd = [
        "curl", "-u", f"{JENKINS_USER}:{JENKINS_TOKEN}", "-sg",
        f"{JENKINS_URL}job/{formatted_job_name}/api/json?tree=allBuilds[number,url]"
    ]
    output = run_command(curl_cmd)
    try:
        builds = json.loads(output).get("allBuilds", [])
        return [build["number"] for build in builds]
    except json.JSONDecodeError:
        print(f"Failed to fetch builds for {job_name}")
        return []
 
# def download_build_logs(job_name, job_path):
#     """Download console logs for all builds of a job."""
#     build_numbers = get_build_numbers(job_name)
#     for build_num in build_numbers:
#         log_path = os.path.join(OUTPUT_DIR, job_path, f"build_{build_num}.log")
#         log_url = f"{JENKINS_URL}job/{job_name}/{build_num}/consoleText"
 
#         print(f"Downloading log for {job_name} - Build {build_num}")
#         with open(log_path, "w") as log_file:
#             subprocess.run(["curl", "-u", f"{JENKINS_USER}:{JENKINS_TOKEN}", "-s", log_url], stdout=log_file)


def download_build_logs(job_name, job_path):
    """Download console logs for all builds of a job."""
    formatted_job_name = format_jenkins_job_name(job_name)
    build_numbers = get_build_numbers(job_name)
    for build_num in build_numbers:
        log_path = os.path.join(OUTPUT_DIR, job_path, f"build_{build_num}.log")
        log_url = f"{JENKINS_URL}job/{formatted_job_name}/{build_num}/consoleText"
 
        print(f"Downloading log for {job_name} - Build {build_num}")
        with open(log_path, "w") as log_file:
            subprocess.run(["curl", "-u", f"{JENKINS_USER}:{JENKINS_TOKEN}", "-s", log_url], stdout=log_file)
 
 
if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    jobs = get_jobs_in_folder()
    for job in jobs:
        download_job_config(job)