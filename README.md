# Jenkins Backup Scripts

A comprehensive Python-based solution for backing up and restoring Jenkins jobs, folders, and build logs. This project provides two implementation approaches: Jenkins CLI-based and curl-based, allowing flexibility based on your environment.

## Table of Contents

- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
  - [Creating Backups](#creating-backups)
  - [Restoring Jobs](#restoring-jobs)
- [Scripts Overview](#scripts-overview)
- [Folder Structure](#folder-structure)
- [Technical Details](#technical-details)
- [Troubleshooting](#troubleshooting)
- [Documentation](#documentation)

## Features

- Backup all Jenkins jobs and folders with hierarchical structure preservation
- Optional build log backup for pipeline jobs
- Selective or bulk job restoration
- Two implementation approaches:
  - **Jenkins CLI version**: Uses Java-based `jenkins-cli.jar`
  - **curl version**: Pure HTTP API approach (no Java dependency)
- Automatic detection of folders vs jobs
- Create or update jobs during restoration
- Interactive job selection for restoration

## Requirements

### Common Requirements

- Administrative Jenkins user access with Password or API Token
- Python 3.x installed on your machine
- Network access to Jenkins instance

### Jenkins CLI Version (Additional)

- Java Runtime Environment (preferably >21, compatible with your Jenkins version)
- `jenkins-cli.jar` file downloaded from your Jenkins instance

### curl Version

- No additional requirements (Python only)

## Installation

### 1. Clone or Download This Repository

```bash
git clone <repository-url>
cd Jenkins-Backup-Scripts
```

### 2. Obtain Jenkins API Token

1. Log in to your Jenkins dashboard
2. Click on your username dropdown and select **Configure**
3. Navigate to the **API Token** section
4. Click **Add new Token**, provide a name, and click **Generate**
5. Copy and save the generated token securely

### 3. Download Jenkins CLI (For CLI Version Only)

1. Navigate to **Manage Jenkins** > **Jenkins CLI**
2. Download `jenkins-cli.jar` from the provided link
3. Place the file in your project directory or note its path

## Configuration

Each script requires configuration of the following variables at the top of the file:

```python
# Required for all versions
JENKINS_URL = "http://localhost:8080/"  # Your Jenkins URL
JENKINS_USER = "your-username"           # Your Jenkins username
JENKINS_TOKEN = "your-api-token"         # Your API token or password

# Required for CLI version only
JENKINS_CLI = "jenkins-cli.jar"          # Path to jenkins-cli.jar

# Directory paths
OUTPUT_DIR = "jenkins_backup"            # For backup scripts
INPUT_DIR = "jenkins_backup"             # For restore scripts
```

**Important:** Update these values in each script before running them.

## Usage

### Creating Backups

#### Option 1: Backup Jobs Only (Jenkins CLI)

```bash
python create_job_backup.py
```

This will:
- Download all job and folder configuration XML files
- Preserve the hierarchical folder structure
- Save to the `OUTPUT_DIR` directory

#### Option 2: Backup Jobs Only (curl)

```bash
python curl_create_job_backup.py
```

Same functionality as Option 1, but uses curl commands instead of Jenkins CLI.

#### Option 3: Backup Jobs + Build Logs (Jenkins CLI)

```bash
python create_job_and_log_backup.py
```

This will:
- Download all job and folder configuration XML files
- Download build logs for each job
- Preserve the hierarchical folder structure
- Save to the `OUTPUT_DIR` directory

#### Option 4: Backup Jobs + Build Logs (curl)

```bash
python curl_create_job_and_log_backup.py
```

Same functionality as Option 3, but uses curl commands instead of Jenkins CLI.

### Restoring Jobs

#### Restore Using Jenkins CLI

```bash
python restore_jobs.py
```

#### Restore Using curl

```bash
python curl_restore_jobs.py
```

Both restore scripts will:
1. Scan the `INPUT_DIR` for backed-up jobs
2. Display a numbered list of available jobs with their status
3. Prompt you to select jobs to restore:
   - Enter comma-separated numbers (e.g., `1,3,5,10`)
   - Enter `all` to restore everything
4. Create new jobs or update existing ones

**Example Output:**

```
Available jobs in backup:

1. AB (Folder already present in Jenkins)
2. AB/alpha (Job already present in Jenkins)
3. AB/bravo (Job already present in Jenkins)
4. ABC (Folder already present in Jenkins)
5. ABCD
6. echo

Enter job numbers to create/update (comma-separated, or 'all' to update everything): 1,5,6
```

## Scripts Overview

### Jenkins CLI Version

| Script | Description |
|--------|-------------|
| `create_job_backup.py` | Downloads all jobs/folders maintaining folder structure using Jenkins CLI |
| `create_job_and_log_backup.py` | Downloads jobs/folders + build logs using Jenkins CLI and curl |
| `restore_jobs.py` | Restores jobs from backup to Jenkins using Jenkins CLI |

### curl Version

| Script | Description |
|--------|-------------|
| `curl_create_job_backup.py` | Downloads all jobs/folders maintaining folder structure using curl |
| `curl_create_job_and_log_backup.py` | Downloads jobs/folders + build logs using curl |
| `curl_restore_jobs.py` | Restores jobs from backup to Jenkins using curl |

### Utility Scripts

| Script | Description |
|--------|-------------|
| `get_jobs.py` | Lists all jobs in Jenkins |
| `get_jobs_build_log.py` | Retrieves build logs for specific jobs |

## Folder Structure

### Generated Backup Structure

```
jenkins_backup/
├── AB/                                    (Folder)
│   ├── config.xml                         (Folder config file)
│   ├── alpha/                             (Job)
│   │   ├── config.xml                     (Job config file)
│   │   ├── build_1.log                    (Build log - optional)
│   │   ├── build_2.log
│   │   └── build_3.log
│   └── beta/
│       └── config.xml
├── ABC/
│   └── config.xml
└── standalone-job/
    └── config.xml
```

### Identifying Folders vs Jobs

- **Folder config.xml**: Starts with `<com.cloudbees.hudson.plugins.folder.Folder>` tag
- **Job config.xml**: Starts with `<flow-definition>` tag

## Technical Details

### Jenkins CLI Commands Used

```bash
# List all jobs in a folder
java -jar jenkins-cli.jar -s <url> -auth <user>:<token> list-jobs [folder-name]

# Get job/folder configuration
java -jar jenkins-cli.jar -s <url> -auth <user>:<token> get-job <job-name>

# Create new job
java -jar jenkins-cli.jar -s <url> -auth <user>:<token> create-job <job-name> < config.xml

# Update existing job
java -jar jenkins-cli.jar -s <url> -auth <user>:<token> update-job <job-name> < config.xml

# Get build log
java -jar jenkins-cli.jar -s <url> -auth <user>:<token> console <job-name> <build-number>
```

### curl Commands Used

```bash
# Get jobs list
curl -u <user>:<token> <url>/api/json?tree=jobs[name,url]

# Get job config
curl -u <user>:<token> <url>/job/<job-name>/config.xml

# Get build numbers
curl -u <user>:<token> <url>/job/<job-name>/api/json?tree=allBuilds[number,url]

# Get build log
curl -u <user>:<token> <url>/job/<job-name>/<build-number>/consoleText

# Get CSRF crumb (for creating/updating jobs)
curl -u <user>:<token> <url>/crumbIssuer/api/json

# Create job
curl -X POST '<url>/createItem?name=<job-name>' \
  --header "Content-Type: application/xml" \
  --header "Jenkins-Crumb: <crumb>" \
  -d @config.xml

# Update job
curl -X POST '<url>/job/<job-name>/config.xml' \
  --header "Content-Type: application/xml" \
  --header "Jenkins-Crumb: <crumb>" \
  -d @config.xml
```

## Troubleshooting

### Authentication Issues

**Problem:** Commands fail with authentication errors

**Solution:**
1. Try using your Jenkins password first
2. If password authentication is disabled, generate and use an API token
3. Test authentication with:
   ```bash
   java -jar jenkins-cli.jar -s <url> -auth <user>:<password> list-jobs
   ```

### Java Version Compatibility

**Problem:** Jenkins CLI fails with Java version errors

**Solution:**
- Ensure Java Runtime Environment version is compatible with your Jenkins version
- Preferably use Java 11 or newer (Java 21+ recommended)

### Permission Errors

**Problem:** Unable to create/update jobs

**Solution:**
- Ensure your user has administrative privileges in Jenkins
- Check that the user has appropriate permissions for job creation and configuration

### CSRF Protection Issues (curl version)

**Problem:** curl commands fail with CSRF errors

**Solution:**
- The scripts automatically handle CSRF crumb retrieval
- Ensure your Jenkins instance allows API access
- Check that CSRF protection is properly configured in Jenkins

### Empty Backup

**Problem:** Backup directory is created but contains no jobs

**Solution:**
- Verify Jenkins URL is correct and accessible
- Check credentials are valid
- Ensure the Jenkins user has read permissions for all jobs

## Documentation

For detailed documentation including screenshots and step-by-step guides, refer to:
- `Jenkins_Backup_Documentation.pdf`
- `Jenkins_Backup_Documentation.docx`

## Limitations

- Does not backup complete workspace data (only configuration files)
- Does not backup plugins or global Jenkins configuration
- Some metadata from the Jenkins internal structure may not be included

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is provided as-is for backup and restoration of Jenkins configurations.

## Support

For issues or questions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review the detailed PDF documentation
3. Open an issue in the repository

---

**Note:** Always test restore operations in a non-production Jenkins environment first to ensure compatibility and correctness.
