from storage.storage import PrivateMediaStorage


def upload_file_to_aws(full_filename, icon):
    media_storage = PrivateMediaStorage()
    aws_icon = media_storage.open(full_filename, "w")
    for chunk in icon.chunks():
        try:
            aws_icon.write(chunk)
        except Exception as e:
            print(e)
    aws_icon.close()


def remove_file_from_aws(source):
    media_storage = PrivateMediaStorage()
    try:
        media_storage.delete(f"{source}")
        return True
    except Exception as e:
        print(str(e))
        return False


def download_file_from_aws(source):

    with PrivateMediaStorage().open(str(source)) as s3_file:
        return s3_file
