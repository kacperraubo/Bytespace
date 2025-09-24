import re
import typing

from django import forms

from account.models import Accounts
from utilities.fields import MultipleFileField
from utilities.unit_converter import b_to_mb_converter

from .models import File, Folder, HardDrive, Url


def clean_resource_name(name: str) -> str:
    pattern = re.compile(r"^[a-zA-Z0-9_ -]+$")
    if not pattern.match(name):
        raise forms.ValidationError(
            "The resource name can contain letters, numbers and the characters _ and -."
        )

    return name


class CreateResourceForm(forms.Form):
    parent_folder_id = forms.IntegerField(
        error_messages={"required": "You must select a folder."}
    )
    parent: Folder

    def __init__(self, *args, user: Accounts, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        parent_folder_id = self.cleaned_data.get("parent_folder_id")

        self.parent = Folder.objects.filter(id=parent_folder_id, user=self.user).first()
        if not self.parent:
            raise forms.ValidationError("The folder does not exist.")

        return self.cleaned_data


class CreateFolderForm(CreateResourceForm):
    name = forms.CharField(
        max_length=120,
        error_messages={
            "required": "You must enter a name.",
            "max_length": "The folder name is too long.",
        },
    )

    def clean_name(self):
        return clean_resource_name(self.cleaned_data.get("name"))

    def save(self) -> Folder:
        folder = Folder.objects.create(
            folder=self.parent,
            user=self.user,
            name=self.cleaned_data.get("name"),
            index=self.parent.resource_count,
        )

        return folder


class UploadFilesForm(CreateResourceForm):
    files = MultipleFileField(
        error_messages={"required": "You must select at least one file."},
    )

    def clean_files(self):
        files = self.cleaned_data.get("files")

        total_file_size = 0
        for file in files:
            total_file_size += file.size

            if file.size > 650 * 1024 * 1024:
                raise forms.ValidationError(
                    f"The {file} file exceeds the maximum file size. The maximum file size is 650MB."
                )

        hard_drive = HardDrive.objects.get(user=self.user)
        if not hard_drive.is_enough_memory(file_size=total_file_size):
            raise forms.ValidationError(f"You don't have enough memory.")

        return files

    def save(self) -> typing.List[File]:
        hard_drive = HardDrive.objects.get(user=self.user)

        file_models = []
        for [index, file] in enumerate(self.cleaned_data.get("files")):
            file_models.append(
                File.objects.create(
                    folder=self.parent,
                    file=file,
                    name=file.name,
                    index=self.parent.resource_count,
                )
            )
            hard_drive.used_memory += b_to_mb_converter(file.size)
            hard_drive.save()

        return file_models


class CreateUrlForm(CreateResourceForm):
    url = forms.URLField(
        error_messages={"required": "You must enter a url."},
    )

    def clean(self):
        super().clean()

        url = self.cleaned_data.get("url")

        if Url.objects.filter(url=url, folder=self.parent).exists():
            raise forms.ValidationError("The url already exists.")

        return self.cleaned_data

    def save(self) -> Url:
        return Url.objects.create(
            folder=self.parent,
            url=self.cleaned_data.get("url"),
            index=self.parent.resource_count,
        )


class DeleteResourceForm(forms.Form):
    id = forms.IntegerField(error_messages={"required": "You must select a resource."})
    type = forms.ChoiceField(
        choices=[("folder", "Folder"), ("file", "File"), ("url", "Url")],
    )
    resource: typing.Union[Folder, File, Url]

    def __init__(self, *args, user: Accounts, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        super().clean()

        id: int = self.cleaned_data.get("id")
        type: str = self.cleaned_data.get("type")

        if type == "folder":
            self.resource = Folder.objects.filter(id=id, user=self.user).first()
        elif type == "file":
            self.resource = File.objects.filter(id=id, folder__user=self.user).first()
        elif type == "url":
            self.resource = Url.objects.filter(id=id, folder__user=self.user).first()

        if not self.resource:
            raise forms.ValidationError("The resource does not exist.")

        return self.cleaned_data


class EditResourceNameForm(forms.Form):
    id = forms.IntegerField(error_messages={"required": "You must select a resource."})
    type = forms.ChoiceField(
        choices=[("folder", "Folder"), ("file", "File"), ("url", "Url")],
        error_messages={"required": "You must select a resource type."},
    )
    name = forms.CharField(
        max_length=120,
        error_messages={
            "required": "You must enter a name.",
            "max_length": "The name is too long.",
        },
    )
    resource: typing.Union[Folder, File, Url]

    def __init__(self, *args, user: Accounts, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        super().clean()

        id: int = self.cleaned_data.get("id")
        type: str = self.cleaned_data.get("type")

        if type == "folder":
            self.resource = Folder.objects.filter(id=id, user=self.user).first()
        elif type == "file":
            self.resource = File.objects.filter(id=id, folder__user=self.user).first()
        elif type == "url":
            self.resource = Url.objects.filter(id=id, folder__user=self.user).first()
        else:
            raise forms.ValidationError("The resource type is incorrect.")

        if not self.resource:
            raise forms.ValidationError("The resource does not exist.")

        return self.cleaned_data

    def clean_name(self):
        return clean_resource_name(self.cleaned_data.get("name"))

    def save(self) -> typing.Union[Folder, File, Url]:
        if isinstance(self.resource, Url):
            self.resource.url = self.cleaned_data.get("name")
        else:
            self.resource.name = self.cleaned_data.get("name")

        self.resource.save()

        return self.resource


class TransferResourceForm(forms.Form):
    id = forms.IntegerField(error_messages={"required": "You must select a resource."})
    type = forms.ChoiceField(
        choices=[("folder", "Folder"), ("file", "File"), ("url", "Url")],
        error_messages={"required": "You must select a resource type."},
    )
    destination_folder_id = forms.IntegerField(
        error_messages={"required": "You must select a folder."},
    )
    resource: typing.Union[Folder, File, Url]
    destination_folder: Folder

    def __init__(self, *args, user: Accounts, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        super().clean()

        id: int = self.cleaned_data.get("id")
        type: str = self.cleaned_data.get("type")

        if type == "folder":
            self.resource = Folder.objects.filter(id=id, user=self.user).first()
        elif type == "file":
            self.resource = File.objects.filter(id=id, folder__user=self.user).first()
        elif type == "url":
            self.resource = Url.objects.filter(id=id, folder__user=self.user).first()
        else:
            raise forms.ValidationError("The resource type is incorrect.")

        if not self.resource:
            raise forms.ValidationError("The resource does not exist.")

        if isinstance(self.resource, Folder) and self.resource.is_root:
            raise forms.ValidationError("You cannot move the root folder.")

        destination_folder_id = self.cleaned_data.get("destination_folder_id")
        self.destination_folder = Folder.objects.filter(
            id=destination_folder_id, user=self.user
        ).first()

        if not self.destination_folder:
            raise forms.ValidationError("The folder does not exist.")

        if self.destination_folder == self.resource:
            raise forms.ValidationError("Cannot transfer to self.")

        if self.destination_folder == self.resource.folder:
            raise forms.ValidationError(
                "The resource is already in the destination folder."
            )

        return self.cleaned_data

    def save(self) -> typing.Union[Folder, File, Url]:
        resources_with_higher_index_in_source_folder = (
            self.resource.folder.get_resources_with_index_gt(self.resource.index)
        )

        self.resource.folder = self.destination_folder
        self.resource.index = self.destination_folder.resource_count
        self.resource.save()

        for resource in resources_with_higher_index_in_source_folder:
            resource.index -= 1
            resource.save()

        return self.resource


class MoveResourceForm(forms.Form):
    id = forms.IntegerField(error_messages={"required": "You must select a resource."})
    type = forms.ChoiceField(
        choices=[("folder", "Folder"), ("file", "File"), ("url", "Url")],
        error_messages={"required": "You must select a resource type."},
    )
    index = forms.IntegerField(
        error_messages={"required": "You must enter an index."},
    )
    resource: typing.Union[Folder, File, Url]

    def __init__(self, *args, user: Accounts, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        super().clean()

        id: int = self.cleaned_data.get("id")
        type: str = self.cleaned_data.get("type")
        index: int = self.cleaned_data.get("index")

        if type == "folder":
            self.resource = Folder.objects.filter(id=id, user=self.user).first()
        elif type == "file":
            self.resource = File.objects.filter(id=id, folder__user=self.user).first()
        elif type == "url":
            self.resource = Url.objects.filter(id=id, folder__user=self.user).first()
        else:
            raise forms.ValidationError("The resource type is incorrect.")

        if not self.resource:
            raise forms.ValidationError("The resource does not exist.")

        if isinstance(self.resource, Folder) and self.resource.is_root:
            raise forms.ValidationError("You cannot move the root folder.")

        if index < 0 or index >= self.resource.folder.resource_count - 1:
            raise forms.ValidationError("The index is incorrect.")

        return self.cleaned_data

    def save(self) -> typing.Union[Folder, File, Url]:
        index = self.cleaned_data.get("index")

        if self.resource.index < index:
            range_start = self.resource.index + 1
            range_end = index
        else:
            range_start = index
            range_end = self.resource.index - 1

        resources = self.resource.folder.get_resources_with_index_in_range(
            range_start, range_end
        )

        for resource in resources:
            resource.index += 1 if self.resource.index > index else -1
            resource.save()

        self.resource.index = index
        self.resource.save()

        return self.resource


class EditFolderPrivacyForm(forms.Form):
    id = forms.IntegerField(error_messages={"required": "You must select a folder."})
    is_public = forms.BooleanField(
        error_messages={"required": "You must select a publicity status."},
        required=False,
    )
    folder: Folder

    def __init__(self, *args, user: Accounts, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        super().clean()

        id: int = self.cleaned_data.get("id")

        self.folder = Folder.objects.filter(id=id, user=self.user).first()
        if not self.folder:
            raise forms.ValidationError("The folder does not exist.")

        return self.cleaned_data

    def save(self) -> Folder:
        self.folder.is_public = self.cleaned_data.get("is_public")
        self.folder.save()

        return self.folder
