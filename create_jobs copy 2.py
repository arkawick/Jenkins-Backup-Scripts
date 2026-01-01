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
    stdout, stderr = run_cli_command(["get-job", job_name])
    return not stderr.startswith("ERROR: No such job")
 
def create_or_update_job(job_name, config_path, parent_path="", update_mode="b"):
    # Create/update a job/folder in Jenkins based on the selected update mode
    job_full_name = f"{parent_path}/{job_name}" if parent_path else job_name
 
    if job_exists(job_full_name):
        if update_mode == "a":
            run_cli_command(["update-job", job_full_name], input_file=config_path)
            print(f"Updated: {job_full_name}")
        elif update_mode == "b":
            choice = input(f"Job '{job_full_name}' already exists. Do you want to update it? (yes/no): ").strip().lower()
            if choice == "yes" or choice == "y":
                run_cli_command(["update-job", job_full_name], input_file=config_path)
                print(f"Updated: {job_full_name}")
            else:
                print(f"Skipped: {job_full_name}")
    else:
        run_cli_command(["create-job", job_full_name], input_file=config_path)
        print(f"Created: {job_full_name}")
 
def process_folder(folder_path, parent_path="", update_mode="b"):
    """Recursively process folders and create/update jobs based on the selected update mode."""
    items = sorted(os.listdir(folder_path))  
 
    # create/update folders
    for item in items:
        item_path = os.path.join(folder_path, item)
        if os.path.isdir(item_path):
            config_path = os.path.join(item_path, "config.xml")
            if os.path.exists(config_path) and is_folder(config_path):
                create_or_update_job(item, config_path, parent_path, update_mode)
                process_folder(item_path, f"{parent_path}/{item}" if parent_path else item, update_mode)
 
    # reate/update jobs inside folders
    for item in items:
        item_path = os.path.join(folder_path, item)
        if os.path.isdir(item_path):
            config_path = os.path.join(item_path, "config.xml")
            if os.path.exists(config_path) and not is_folder(config_path):
                create_or_update_job(item, config_path, parent_path, update_mode)
 
if __name__ == "__main__":
    if os.path.exists(INPUT_DIR):
        mode = input("Choose update mode:\n a. update-all \n b. ask one by one \n Enter option: ").strip().lower()
        if mode not in ["a", "b"]:
            print("Invalid option! Defaulting to 'ask one by one' mode.")
            mode = "b"
        
        process_folder(INPUT_DIR, update_mode=mode)
    else:
        print("Backup directory not found!")