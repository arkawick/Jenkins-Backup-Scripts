import os
import subprocess
 
JENKINS_URL = "http://localhost:8080/"
JENKINS_USER = "Arka"
JENKINS_TOKEN = "11191850d2244bcd31cab7d2e07e21f8f5"
JENKINS_CLI = "jenkins-cli.jar"
OUTPUT_DIR = "jenkins_backup"
 
def run_cli_command(command):
    """Run a Jenkins CLI command and return the output."""
    full_command = ["java", "-jar", JENKINS_CLI, "-s", JENKINS_URL, "-auth", f"{JENKINS_USER}:{JENKINS_TOKEN}"] + command
    result = subprocess.run(full_command, capture_output=True, text=True)
    return result.stdout.strip()
 
def get_jobs_in_folder(folder_name=""):
    """Get all jobs inside a folder."""
    command = ["list-jobs"] if not folder_name else ["list-jobs", folder_name]
    jobs_output = run_cli_command(command)
    return jobs_output.split("\n") if jobs_output else []
 
def is_folder(config_path):
    """Check if the config.xml file belongs to a folder."""
    with open(config_path, "r") as f:
        first_two_lines = [f.readline().strip(), f.readline().strip()]
    return any("<com.cloudbees.hudson.plugins.folder.Folder" in line for line in first_two_lines)
    # return any(line.startswith("<com.cloudbees.hudson.plugins.folder.Folder") for line in first_two_lines)
 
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
        print(f"Folder detected: {job_full_name}, creating sub-directory and fetching sub-jobs (if present)...")
        sub_jobs = get_jobs_in_folder(job_full_name)
        for sub_job in sub_jobs:
            download_job_config(sub_job, job_full_name)
    else:
        print(f"Saved job: {config_path}")
 
if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    jobs = get_jobs_in_folder()
    for job in jobs:
        download_job_config(job)