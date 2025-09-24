from storage.models import Folder


def get_folder_history(folder, only_public=False):

    previous_folders = list()
    prev_folder = folder
    while prev_folder:
        previous_folders.insert(0, prev_folder)
        if only_public:
            prev_folder = Folder.objects.filter(
                id=prev_folder.parent_folder_id, is_public=True
            ).first()
        else:
            prev_folder = Folder.objects.filter(id=prev_folder.parent_folder_id).first()

    return previous_folders


def get_next_folders(folder, only_public=False):
    next_folders = list()
    current_folders = [folder]

    while current_folders:
        next_folders.extend(current_folders)
        temp_folders = [*current_folders]
        current_folders.clear()
        for folder in temp_folders:
            if only_public:
                temp_folder = Folder.objects.filter(
                    parent_folder_id=folder.id, is_public=True
                )
                current_folders.extend(temp_folder)
            else:
                temp_folder = Folder.objects.filter(parent_folder_id=folder.id)
                current_folders.extend(temp_folder)
    return next_folders


def get_public_folders(folder):
    prev_folders = get_folder_history(folder, only_public=True)
    next_folders = get_next_folders(folder, only_public=True)[
        1:
    ]  # Without a given folder to avoid duplication.
    return [*prev_folders, *next_folders]
