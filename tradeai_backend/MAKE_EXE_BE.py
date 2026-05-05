import glob
import subprocess
import os
import sys
import shutil

current_directory = os.getcwd()
file_name = 'manage'
curr_exe_name = 'backend'
dist_path = os.path.join(current_directory, "EXECUTABLE_EXE")

# Define path to venv python
venv_dir = os.path.join(current_directory, 'venv')
venv_python = os.path.join(venv_dir, 'Scripts', 'python.exe')

if not os.path.exists(venv_python):
    print(f"Error: Virtual environment not found at {venv_dir}")
    sys.exit(1)

print(f"Starting build process using interpreter: {venv_python}")

# Update environment for the build
env = os.environ.copy()
env['PYTHONPATH'] = current_directory

# 1. Install/Update requirements
for req_txt in glob.glob(os.path.join(current_directory, "*reqs.txt")):
    print(f"Checking requirements from {req_txt}...")
    subprocess.run([venv_python, "-m", "pip", "install", "-r", req_txt], check=True, env=env)

# 2. Ensure pyinstaller is installed in venv
subprocess.run([venv_python, "-m", "pip", "install", "pyinstaller"], check=True, env=env)

# 3. Run PyInstaller
manage_py = os.path.join(current_directory, f"{file_name}.py")
if os.path.exists(manage_py):
    print(f"\n>>> Starting PyInstaller Build for {manage_py} <<<\n")
    
    site_packages = os.path.join(venv_dir, 'Lib', 'site-packages')
    
    cmd = [
        venv_python, "-m", "PyInstaller",
        "--onefile",
        "--name", curr_exe_name,
        "--distpath", dist_path,
        "--paths", site_packages,
        "--clean",
        "--noconfirm",
        manage_py
    ]
    
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    for line in process.stdout:
        print(line, end='')
    
    process.wait()
    if process.returncode != 0:
        print(f"\nBuild failed with exit code {process.returncode}")
        sys.exit(process.returncode)

# 4. Copy Required Data Files to the distribution folder
print("\n>>> Copying required data files to EXECUTABLE_EXE <<<\n")

# Copy db.sqlite3 (Critical for your settings and proxy config)
db_source = os.path.join(current_directory, "db.sqlite3")
db_dest = os.path.join(dist_path, "db.sqlite3")
if os.path.exists(db_source):
    shutil.copy2(db_source, db_dest)
    print(f"Copied {db_source} to {db_dest}")
else:
    print("Warning: db.sqlite3 not found in root directory.")

# Copy templates folder
templates_source = os.path.join(current_directory, "templates")
templates_dest = os.path.join(dist_path, "templates")
if os.path.exists(templates_source):
    if os.path.exists(templates_dest):
        shutil.rmtree(templates_dest)
    shutil.copytree(templates_source, templates_dest)
    print(f"Copied templates/ to {templates_dest}")

# 5. Cleanup
spec_file = os.path.join(current_directory, f"{curr_exe_name}.spec")
if os.path.exists(spec_file):
    try:
        os.remove(spec_file)
        print(f"Cleaned up {spec_file}")
    except Exception as e:
        print(f"Error removing {spec_file}: {e}")

print("\nSUCCESS: Build completed and data files synced! Check the 'EXECUTABLE_EXE' folder.")
