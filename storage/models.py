from __future__ import annotations

import secrets
import typing

from django.db import models

from account.models import Accounts

from .storage import PrivateMediaStorage


def get_token():
    return secrets.token_urlsafe(16)


def file_upload_to(instance, filename):
    return f"{instance.folder.user.id}/{instance.folder.id}/{secrets.token_hex(16)}"


class Folder(models.Model):
    folder: typing.Optional[Folder] = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="folders"
    )
    user = models.ForeignKey(Accounts, on_delete=models.CASCADE, related_name="folders")
    name = models.CharField(max_length=120)
    parent_folder_id = models.IntegerField(null=True, blank=True)
    is_public = models.BooleanField(default=False)
    token = models.CharField(max_length=100, default=get_token, unique=True)
    index = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Folder name: {self.name}"

    def get_history(self, with_self: bool = False, from_root: bool = False):
        history = [self] if with_self else []
        folder = self.folder

        while folder:
            history.append(folder)
            folder = folder.folder

        if from_root:
            history = history[::-1]

        return history

    @property
    def history(self):
        return self.get_history(with_self=False, from_root=True)

    @property
    def resources(self) -> typing.List[typing.Union[Folder, File, Url]]:
        return list(self.folders.all()) + list(self.files.all()) + list(self.urls.all())

    @property
    def sorted_resources(self) -> typing.List[typing.Union[Folder, File, Url]]:
        return sorted(self.resources, key=lambda x: x.index)

    @property
    def resource_count(self) -> int:
        return len(self.resources)

    @property
    def is_root(self) -> bool:
        return self.folder is None

    @property
    def type(self) -> str:
        return "folder"

    @property
    def recursive_files(self) -> typing.List[File]:
        files = []

        for folder in self.folders.all():
            files.extend(folder.recursive_files)

        files.extend(self.files.all())

        return files

    def get_resources_with_index_gt(
        self, index: int
    ) -> typing.List[typing.Union[Folder, File, Url]]:
        return [resource for resource in self.resources if resource.index > index]

    def get_resources_with_index_lt(
        self, index: int
    ) -> typing.List[typing.Union[Folder, File, Url]]:
        return [resource for resource in self.resources if resource.index < index]

    def get_resources_with_index_in_range(
        self, start: int, end: int
    ) -> typing.List[typing.Union[Folder, File, Url]]:
        return [
            resource for resource in self.resources if start <= resource.index <= end
        ]


class File(models.Model):
    folder = models.ForeignKey(Folder, on_delete=models.CASCADE, related_name="files")
    file = models.FileField(upload_to=file_upload_to, storage=PrivateMediaStorage)
    name = models.TextField(null=True, blank=True)
    token = models.CharField(max_length=100, default=get_token, unique=True)
    index = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"File name: {self.name}"

    @property
    def user(self) -> Accounts:
        return self.folder.user

    @property
    def type(self) -> str:
        return "file"


class Url(models.Model):
    TYPE_CHOICES = [
        ("foder", "Folder"),
        ("file", "File"),
        ("url", "Url"),
    ]

    folder = models.ForeignKey(Folder, on_delete=models.CASCADE, related_name="urls")
    url = models.URLField()
    is_shortcut = models.BooleanField(default=False)
    origin_type = models.CharField(max_length=32, choices=TYPE_CHOICES, default="url")
    index = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Url: {self.url}"

    @property
    def user(self) -> Accounts:
        return self.folder.user

    @property
    def type(self) -> str:
        return "url"


class HardDrive(models.Model):
    user = models.ForeignKey(Accounts, on_delete=models.CASCADE)
    memory_limit = models.FloatField()  # MB
    used_memory = models.FloatField(default=0)  # MB

    def is_enough_memory(self, file_size):
        file_size_mb = file_size / (1024 * 1024)
        return self.used_memory + file_size_mb < self.memory_limit
