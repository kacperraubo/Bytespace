import typing
from account.models import Accounts
from storage.models import Folder, File, Url


def get_resources_in_root_folder(user: Accounts):
    return (
        list(Folder.objects.filter(user=user, folder=None))
        + list(File.objects.filter(folder__user=user, folder=None))
        + list(Url.objects.filter(folder__user=user, folder=None))
    )


def get_parent_folders(
    resource: typing.Union[Folder, File, Url],
    include_self: bool = False,
    from_root: bool = False,
):
    parent_folders = [resource] if include_self else []

    while resource.folder:
        parent_folders.append(resource.folder)
        resource = resource.folder

    if from_root:
        parent_folders = parent_folders[::-1]

    return parent_folders
