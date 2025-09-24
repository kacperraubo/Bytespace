import enum
import json
import typing

from magic import Magic
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import View

from utilities.aws import download_file_from_aws
from utilities.generate_meta_tags import generate_meta_tags
from utilities.responses import (
    ApiErrorKwargsResponse,
    ApiErrorMessageAndCodeResponse,
    ApiFormErrorResponse,
    ApiSuccessKwargsResponse,
)
from utilities.unit_converter import b_to_mb_converter, mb_to_gb_converter

from .forms import (
    CreateFolderForm,
    CreateUrlForm,
    DeleteResourceForm,
    EditFolderPrivacyForm,
    EditResourceNameForm,
    MoveResourceForm,
    TransferResourceForm,
    UploadFilesForm,
)
from .models import File, Folder, HardDrive, Url


class ErrorCode(enum.IntEnum):
    RESOURCE_NOT_FOUND = 100003
    FOLDER_NOT_FOUND = 100004
    FILE_NOT_FOUND = 100005
    URL_NOT_FOUND = 100006
    INVALID_INPUT_DATA = 100007


class FolderView(View):
    def get(self, request: HttpRequest, folder_token: typing.Optional[str] = None):
        if folder_token is None:
            if not request.user.is_authenticated:
                return redirect(reverse("login"))

            folder = request.user.root_folder
        else:
            folder = get_object_or_404(Folder, token=folder_token)

        if not folder.user == request.user and not folder.is_public:
            raise Http404("Page not found")

        if folder.is_root:
            redirect(reverse("home"))

        context = {
            "folder": folder,
            "meta_tags": self.generate_meta_tags(folder_token),
        }

        if request.user.is_authenticated:
            context.update(self.get_hard_drive_data())

        return render(request, "storage/home.html", context)

    def get_hard_drive_data(self):
        hard_drive = HardDrive.objects.get(user=self.request.user)

        return {
            "used_memory": mb_to_gb_converter(hard_drive.used_memory),
            "memory_limit": mb_to_gb_converter(hard_drive.memory_limit),
        }

    def generate_meta_tags(self, folder_token: str):
        return generate_meta_tags(
            "Bytespace · Your Internet space for bytes",
            "A place to store your files.",
            self.request.build_absolute_uri(
                reverse("folder", kwargs={"folder_token": folder_token})
            ),
        )


class FileView(View):
    def get(self, request: HttpRequest, id: int):
        file = get_object_or_404(File, id=id)

        if not file.user == request.user and not file.folder.is_public:
            raise Http404("Page not found")

        context = {
            "file": file,
            "meta_tags": self.generate_meta_tags(file),
        }

        return render(request, "storage/file.html", context)

    def generate_meta_tags(self, file: File):
        return generate_meta_tags(
            f"{file.name} · Bytespace",
            "A place to store your files.",
            self.request.build_absolute_uri(reverse("file", kwargs={"id": file.id})),
        )


class CreateFolder(LoginRequiredMixin, View):
    def post(self, request: HttpRequest):
        form = CreateFolderForm(json.loads(request.body), user=request.user)

        if not form.is_valid():
            return ApiFormErrorResponse(form)

        form.save()

        return ApiSuccessKwargsResponse(
            message="Folder created successfully.",
            url=reverse("folder", kwargs={"folder_token": form.parent.token}),
        )


class UploadFiles(LoginRequiredMixin, View):
    def post(self, request: HttpRequest):
        form = UploadFilesForm(request.POST, request.FILES, user=request.user)

        if not form.is_valid():
            return ApiFormErrorResponse(form)

        form.save()

        return ApiSuccessKwargsResponse(
            message="Files uploaded successfully.",
            url=reverse("folder", kwargs={"folder_token": form.parent.token}),
        )


class CreateUrl(LoginRequiredMixin, View):
    def post(self, request: HttpRequest):
        form = CreateUrlForm(json.loads(request.body), user=request.user)

        if not form.is_valid():
            return ApiFormErrorResponse(form)

        form.save()

        return ApiSuccessKwargsResponse(
            message="URL created successfully.",
            url=reverse("folder", kwargs={"folder_token": form.parent.token}),
        )


class DeleteResource(LoginRequiredMixin, View):
    def post(self, request: HttpRequest, type: str, id: int):
        form = DeleteResourceForm(user=request.user, data={"id": id, "type": type})

        if not form.is_valid():
            return ApiFormErrorResponse(form)

        resource = form.resource

        if isinstance(resource, Folder) and resource.is_root:
            return ApiErrorMessageAndCodeResponse(
                message="You cannot delete the root folder.",
                code=ErrorCode.INVALID_INPUT_DATA,
            )

        if isinstance(resource, File) or isinstance(resource, Folder):
            self.update_hard_drive_space(resource)

        self.update_indexes(resource)
        resource.delete()

        return ApiSuccessKwargsResponse(
            message="Resource deleted successfully.",
            url=reverse("folder", kwargs={"folder_token": resource.folder.token}),
        )

    def update_hard_drive_space(self, resource: typing.Union[Folder, File]):
        hard_drive = HardDrive.objects.get(user=self.request.user)

        if isinstance(resource, File):
            hard_drive.used_memory -= b_to_mb_converter(resource.file.size)
        else:
            for file in resource.recursive_files:
                hard_drive.used_memory -= b_to_mb_converter(file.file.size)

        hard_drive.save()

    def update_indexes(self, resource: typing.Union[Folder, File, Url]):
        resources_to_update = resource.folder.get_resources_with_index_gt(
            resource.index
        )

        for _resource in resources_to_update:
            _resource.index -= 1
            _resource.save()


class DownloadFile(View):
    def get(self, request: HttpRequest, id: int):
        file = File.objects.filter(id=id).first()

        if not file or not (file.user == request.user or file.folder.is_public):
            return ApiErrorMessageAndCodeResponse(
                message="File not found.", code=ErrorCode.FILE_NOT_FOUND
            )

        try:
            content = download_file_from_aws(file.file)
        except Exception as e:
            return ApiErrorKwargsResponse(message="Something went wrong.", status=500)

        magic = Magic(mime=True)
        mime_type = magic.from_buffer(content.read(2048))

        response = HttpResponse(
            content,
            content_type=mime_type or "application/octet-stream",
            headers={"Content-Disposition": f'attachment; filename="{file.name}"'},
        )

        return response


class EditResourceName(LoginRequiredMixin, View):
    def post(self, request: HttpRequest, type: str, id: int):
        form = EditResourceNameForm(
            user=request.user,
            data={"id": id, "type": type, **json.loads(request.body)},
        )

        if not form.is_valid():
            return ApiFormErrorResponse(form)

        form.save()

        return ApiSuccessKwargsResponse(
            message="Resource name changed successfully.",
            name=form.cleaned_data.get("name"),
        )


class TransferResource(LoginRequiredMixin, View):
    def post(self, request: HttpRequest, type: str, id: int):
        form = TransferResourceForm(
            user=request.user,
            data={"id": id, "type": type, **json.loads(request.body)},
        )

        if not form.is_valid():
            return ApiFormErrorResponse(form)

        form.save()

        return ApiSuccessKwargsResponse(message="Resource transferred successfully.")


class MoveResource(LoginRequiredMixin, View):
    def post(self, request: HttpRequest, type: str, id: int):
        form = MoveResourceForm(
            user=request.user,
            data={"id": id, "type": type, **json.loads(request.body)},
        )

        if not form.is_valid():
            return ApiFormErrorResponse(form)

        form.save()

        return ApiSuccessKwargsResponse(message="Resource moved successfully.")


class EditFolderPrivacy(LoginRequiredMixin, View):
    def post(self, request, id: int):
        form = EditFolderPrivacyForm(
            user=request.user, data={"id": id, **json.loads(request.body)}
        )

        if not form.is_valid():
            return ApiFormErrorResponse(form)

        form.save()

        return ApiSuccessKwargsResponse(
            message="Folder privacy changed successfully.",
            is_public=form.cleaned_data.get("is_public"),
        )
