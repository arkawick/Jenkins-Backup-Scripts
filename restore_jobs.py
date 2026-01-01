import os
import subprocess
 
JENKINS_URL = "http://localhost:8080/"
JENKINS_USER = "Arka"
JENKINS_TOKEN = "11191850d2244bcd31cab7d2e07e21f8f5"
JENKINS_CLI = "jenkins-cli.jar"
INPUT_DIR = "jenkins_backup"
 
def run_cli_command(command, input_file=None):
    full_command = ["java", "-jar", JENKINS_CLI, "-s", JENKINS_URL, "-auth", f"{JENKINS_USER}:{JENKINS_TOKEN}"] + command
    if input_file:
        with open(input_file, "r") as f:
            result = subprocess.run(full_command, stdin=f, capture_output=True, text=True)
    else:
        result = subprocess.run(full_command, capture_output=True, text=True)
    return result.stdout.strip(), result.stderr.strip()
 
def is_folder(config_path):
    # Check if the config.xml file belongs to a folder
    with open(config_path, "r") as f:
        first_two_lines = [f.readline().strip(), f.readline().strip()]
    return any("<com.cloudbees.hudson.plugins.folder.Folder" in line for line in first_two_lines)
 
def job_exists(job_name):
    # Check if a job exists in Jenkins.
    stdout, stderr = run_cli_command(["get-job", job_name])
    return not stderr.startswith("ERROR: No such job")
 
def create_or_update_job(job_name, config_path, parent_path=""):
    
    job_full_name = f"{parent_path}/{job_name}".strip("/") if parent_path else job_name  # Ensure correct paths
 
    if job_exists(job_full_name):
        run_cli_command(["update-job", job_full_name], input_file=config_path)
        print(f"Updated: {job_full_name}")
    else:
        run_cli_command(["create-job", job_full_name], input_file=config_path)
        print(f"Created: {job_full_name}")
 
# def collect_jobs(folder_path, parent_path=""):
#     job_list = []
#     items = sorted(os.listdir(folder_path))
 
#     for item in items:
#         item_path = os.path.join(folder_path, item)
#         if os.path.isdir(item_path):
#             config_path = os.path.join(item_path, "config.xml")
#             if os.path.exists(config_path):
#                 job_full_name = f"{parent_path}/{item}".strip("/") if parent_path else item
#                 status = "(already present in Jenkins)" if job_exists(job_full_name) else ""
#                 job_list.append((item, config_path, parent_path, status))
#                 # Recursively collect sub-jobs
#                 if is_folder(config_path):
#                     job_list.extend(collect_jobs(item_path, job_full_name))  # Pass correct path
 
#     return job_list

def collect_jobs(folder_path, parent_path=""):
    # Collect all jobs and folders inside the backup, displaying their status
    job_list = []
    items = sorted(os.listdir(folder_path))
 
    for item in items:
        item_path = os.path.join(folder_path, item)
        if os.path.isdir(item_path):
            config_path = os.path.join(item_path, "config.xml")
            if os.path.exists(config_path):
                job_full_name = f"{parent_path}/{item}".strip("/") if parent_path else item
                folder = is_folder(config_path)
                if job_exists(job_full_name):
                    status = "(Folder already present in Jenkins)" if folder else "(Job already present in Jenkins)"
                else:
                    status = ""
                job_list.append((item, config_path, parent_path, status))
                # Recursively collect sub-jobs
                if folder:
                    job_list.extend(collect_jobs(item_path, job_full_name))  # Pass correct path
 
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
 
        # Display jobs in a numbered list
        print("\nAvailable jobs in backup:\n")
        for i, (job_name, _, parent_path, status) in enumerate(job_list, start=1):
            job_display_name = f"{parent_path}/{job_name}".strip("/") if parent_path else job_name
            print(f"{i}. {job_display_name} {status}")
 
        # Ask user to enter numbers
        selected = input("\nEnter job numbers to create/update (comma-separated, or 'all' to update everything): ").strip()
 
        if selected.lower() == "all":
            selected_indices = list(range(1, len(job_list) + 1))
        else:
            selected_indices = [int(x) for x in selected.split(",") if x.strip().isdigit()]
 
        # Process selected jobs
        process_selected_jobs(job_list, selected_indices)
 
    else:
        print("Backup directory not found!")