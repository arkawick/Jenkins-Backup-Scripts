import os
import subprocess
import json
 
JENKINS_URL = "http://localhost:8080"
JENKINS_USER = "Arka"
JENKINS_TOKEN = "11191850d2244bcd31cab7d2e07e21f8f5"
INPUT_DIR = "abc_curl_jenkins_backup"
 
def run_curl_command(command):
    """Execute a curl command and return the output."""
    result = subprocess.run(command, capture_output=True, text=True, shell=True)
    return result.stdout.strip(), result.stderr.strip()
 
def get_csrf_crumb():
    """Fetch the CSRF crumb for secure Jenkins requests."""
    command = f'curl -s -u {JENKINS_USER}:{JENKINS_TOKEN} "{JENKINS_URL}/crumbIssuer/api/json"'
    stdout, stderr = run_curl_command(command)
    if stdout:
        crumb_data = json.loads(stdout)
        return crumb_data["crumbRequestField"], crumb_data["crumb"]
    return None, None
 
def is_folder(config_path):
    """Check if a config.xml file belongs to a folder."""
    with open(config_path, "r") as f:
        first_two_lines = [f.readline().strip(), f.readline().strip()]
    return any("<com.cloudbees.hudson.plugins.folder.Folder" in line for line in first_two_lines)
 
# def job_exists(job_name):
#     """Check if a job exists in Jenkins"""
#     command = f'curl -s -u {JENKINS_USER}:{JENKINS_TOKEN} "{JENKINS_URL}/job/{job_name}/api/json"'
#     stdout, stderr = run_curl_command(command)
#     return "No such job" not in stderr and stdout

def job_exists(job_name):
    """Check if a job exists in Jenkins by verifying HTTP status."""
    command = f'curl -s -o /dev/null -w "%{{http_code}}" -u {JENKINS_USER}:{JENKINS_TOKEN} "{JENKINS_URL}/job/{job_name}/api/json"'
    stdout, _ = run_curl_command(command)
    return stdout == "200"  # Job exists only if HTTP response is 200



def create_or_update_job(job_name, config_path, parent_path=""):
    """Create or update a job in Jenkins, ensuring correct URLs for nested jobs."""
    
    # print(f"job_name: {job_name}, config_path: {config_path}, parent_path: {parent_path}")
 
    job_full_name = f"{parent_path}/job/{job_name}" if parent_path else job_name  
 
    # ✅ Fix: Ensure `parent_jenkins_path` only adds `/job/` where needed
    if parent_path:
        parent_jenkins_path = parent_path.replace("/", "/job/") if "/job/" not in parent_path else parent_path
    else:
        parent_jenkins_path = ""
 
    crumb_field, crumb_value = get_csrf_crumb()
    if not crumb_field:
        print("Failed to retrieve CSRF crumb. Aborting operation.")
        return
 
    headers = f'--header "{crumb_field}: {crumb_value}" --header "Content-Type: application/xml"'
 
    if job_exists(job_full_name):
        command = f'curl -k -X POST -u {JENKINS_USER}:{JENKINS_TOKEN} "{JENKINS_URL}/job/{job_full_name}/config.xml" {headers} --data-binary "@{config_path}"'
        print(f"Updated: {job_full_name}")
    else:
        # ✅ Fix: Ensure correct `createItem` URL structure
        if parent_jenkins_path:
            create_url = f"{JENKINS_URL}/job/{parent_jenkins_path}/createItem?name={job_name}"
        else:
            create_url = f"{JENKINS_URL}/createItem?name={job_name}"
        
        # print(f"Corrected create_url: {create_url}")  # Debugging print
        
        command = f'curl -k -X POST -u {JENKINS_USER}:{JENKINS_TOKEN} "{create_url}" {headers} --data-binary "@{config_path}"'
        print(f"Created: {job_full_name}")
 
    run_curl_command(command)
 
def collect_jobs(folder_path, parent_path=""):
    """Recursively collect all jobs and folders, ensuring correct Jenkins path structure."""
    job_list = []
    items = sorted(os.listdir(folder_path))
 
    for item in items:
        item_path = os.path.join(folder_path, item)
        if os.path.isdir(item_path):
            config_path = os.path.join(item_path, "config.xml")
            if os.path.exists(config_path):
                job_full_name = f"{parent_path}/job/{item}" if parent_path else item
                
                if job_exists(job_full_name):
                    status = "(Folder already present in Jenkins)" if is_folder(config_path) else "(Job already present in Jenkins)"
                else:
                    status = "(Missing in Jenkins)"
                
                job_list.append((item, config_path, parent_path, status))
                
                # **Recursive call for nested jobs**
                if is_folder(config_path):
                    job_list.extend(collect_jobs(item_path, job_full_name))
 
    return job_list
 
def process_selected_jobs(job_list, selected_indices):
    """Process only selected jobs based on user input."""
    for index in selected_indices:
        if 1 <= index <= len(job_list):
            job_name, config_path, parent_path, _ = job_list[index - 1]
            create_or_update_job(job_name, config_path, parent_path)
 
if __name__ == "__main__":
    if os.path.exists(INPUT_DIR):
        job_list = collect_jobs(INPUT_DIR)
 
        if not job_list:
            print("No jobs found in the backup.")
            exit()
 
        print("\nAvailable jobs in backup:\n")
        for i, (job_name, _, parent_path, status) in enumerate(job_list, start=1):
            job_display_name = f"{parent_path}/job/{job_name}".strip("/") if parent_path else job_name
            print(f"{i}. {job_display_name} {status}")
 
        selected = input("\nEnter job numbers to create/update (comma-separated, or 'all' to update everything): ").strip()
 
        if selected.lower() == "all":
            selected_indices = list(range(1, len(job_list) + 1))
        else:
            selected_indices = [int(x) for x in selected.split(",") if x.strip().isdigit()]
 
        process_selected_jobs(job_list, selected_indices)
 
    else:
        print("Backup directory not found!")