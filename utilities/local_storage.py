import os
import shutil

from django.conf import settings

# Create your views here.


def delete_user_file(path):
    splited_path = str(path).split("/")
    path = os.path.join(settings.MEDIA_ROOT, *splited_path)
    try:
        os.remove(path)
    except OSError as e:
        print(f"Error deleting {path} file: {e}")
