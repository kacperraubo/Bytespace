from storage.models import File, Folder, Url


def count_folders_in_folder(folder: Folder) -> int:
    return Folder.objects.filter(parent_folder_id=folder.id).count()


def count_files_in_folder(folder: Folder) -> int:
    return File.objects.filter(folder=folder).count()


def count_urls_in_folder(folder: Folder) -> int:
    return Url.objects.filter(folder=folder).count()


def count_resources_in_folder(folder: Folder) -> int:
    return (
        count_folders_in_folder(folder)
        + count_files_in_folder(folder)
        + count_urls_in_folder(folder)
    )
