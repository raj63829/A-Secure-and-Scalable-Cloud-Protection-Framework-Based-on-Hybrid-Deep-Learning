"""
WSGI config for cloud_protection project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cloud_protection.settings')

application = get_wsgi_application()
