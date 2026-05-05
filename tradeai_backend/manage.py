#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
import threading
from TTTFEPS.settings import BASE_DIR, LogsDir

import logging
logger = logging.getLogger('django')

def main(): 
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'TTTFEPS.settings')
    try:
        from django.core.management import execute_from_command_line # type: ignore
        logger.info("Now application started successfully")
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    
    from Brokers.CliDeps.dependencies import Scripbook
    threading.Thread(Scripbook(BASE_DIR / "db.sqlite3").update_scripbook()).start()    
    if "runserver" in sys.argv and "--noreload" not in sys.argv:
        sys.argv.append('--noreload')    
    execute_from_command_line([sys.argv[0], "makemigrations"])
    execute_from_command_line([sys.argv[0], "migrate"])
    execute_from_command_line([sys.argv[0], "createcachetable"])
    execute_from_command_line(sys.argv)    
    

if __name__ == '__main__': 
    main()
      