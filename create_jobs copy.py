import os
import subprocess
 
JENKINS_URL = "http://localhost:8080/"
JENKINS_USER = "Arka"
JENKINS_TOKEN = "11191850d2244bcd31cab7d2e07e21f8f5"
JENKINS_CLI = "jenkins-cli.jar"
INPUT_DIR = "jenkins_backup"
 
def run_cli_command(command, input_file=None):
    """Run a Jenkins CLI command with optional input from a file."""
    full_command = ["java", "-jar", JENKINS_CLI, "-s", JENKINS_URL, "-auth", f"{JENKINS_USER}:{JENKINS_TOKEN}"] + command
    if input_file:
        with open(input_file, "r") as f:
            subprocess.run(full_command, stdin=f)
    else:
        subprocess.run(full_command)
 
def is_folder(config_path):
    """Check if the config.xml file belongs to a folder."""
    with open(config_path, "r") as f:
        first_two_lines = [f.readline().strip(), f.readline().strip()]
    return any("<com.cloudbees.hudson.plugins.folder.Folder" in line for line in first_two_lines)
    # return any(line.startswith("<com.cloudbees.hudson.plugins.folder.Folder") for line in first_two_lines)
 
def create_job_or_folder(job_name, config_path, parent_path=""):
    """Create a folder or job in Jenkins based on its config.xml."""
    job_full_name = f"{parent_path}/{job_name}" if parent_path else job_name
    run_cli_command(["update-job", job_full_name], input_file=config_path) # update-job # create-job
    print(f"Created: {job_full_name}")
 
def process_folder(folder_path, parent_path=""):
    """Recursively process folders and create jobs."""
    items = sorted(os.listdir(folder_path))  # Ensure predictable order
 
    # First, create folders
    for item in items:
        item_path = os.path.join(folder_path, item)
        if os.path.isdir(item_path):
            config_path = os.path.join(item_path, "config.xml")
            if os.path.exists(config_path) and is_folder(config_path):
                create_job_or_folder(item, config_path, parent_path)
                process_folder(item_path, f"{parent_path}/{item}" if parent_path else item)
 
    # Then, create jobs inside folders
    for item in items:
        item_path = os.path.join(folder_path, item)
        if os.path.isdir(item_path):
            config_path = os.path.join(item_path, "config.xml")
            if os.path.exists(config_path) and not is_folder(config_path):
                create_job_or_folder(item, config_path, parent_path)
 
if __name__ == "__main__":
    if os.path.exists(INPUT_DIR):
        process_folder(INPUT_DIR)
    else:
        print("Backup directory not found!")