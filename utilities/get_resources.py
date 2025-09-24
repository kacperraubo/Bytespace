from storage.models import File, Folder, Url


def get_resources_with_higher_index_in_folder(folder: Folder, index: int):
    return [
        *Folder.objects.filter(parent_folder_id=folder.id, index__gt=index),
        *File.objects.filter(folder=folder, index__gt=index),
        *Url.objects.filter(folder=folder, index__gt=index),
    ]
