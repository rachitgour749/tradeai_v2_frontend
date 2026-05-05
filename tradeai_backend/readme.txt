#To setup project 
->pip install django

#To install exiting packages
->pip install -r reqs.txt

#To Create Virtual Environment
-> python -m venv <envname>

#To Enable Virtual Environment
-> .\env\scripts\activate

#To create exe 
pyinstaller --onefile manage.py

#To freeze the existing package into the reqs.txt file
pip freeze > requirements.txt


#To run backend exe 
powershell -NoExit -Command "& '.\manage.exe'"