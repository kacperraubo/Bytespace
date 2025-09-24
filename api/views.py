from urllib.parse import urlparse

from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.views import View

from storage.models import File, Folder, Url

from .models import Token


class Auth(View):
    def dispatch(self, request, *args, **kwargs):
        auth_header = request.headers.get("Authorization", None)
        header_token = auth_header.split(" ")[1]
        try:
            user_token = Token.objects.get(token=header_token)
        except Token.DoesNotExist:
            return JsonResponse(
                {
                    "success": False,
                    "error": {"message": "This user does not exist.", "code": 200002},
                },
                status=404,
            )

        return super().dispatch(request, *args, **kwargs)

    def get(self, request):

        return redirect(reverse("webtop"))


class Webtop(View):
    def get(self, request):
        auth_header = request.headers.get("Authorization", None)
        header_token = auth_header.split(" ")[1]
        try:
            token = Token.objects.get(token=header_token)
        except Token.DoesNotExist:
            return JsonResponse(
                {"error": {"message": "This user does not exist.", "code": 200000}},
                status=404,
            )

        user = token.user
        try:
            webtop_foler = Folder.objects.get(user=user, name__icontains="Pulpit")
        except Folder.DoesNotExist:
            return JsonResponse(
                {
                    "error": {
                        "message": "The webtop folder does not exist.",
                        "code": 200001,
                    }
                },
                status=404,
            )

        parsed_url = urlparse(request.get_raw_uri())
        items = list()
        urls = Url.objects.filter(folder=webtop_foler)

        valid_folder_token = [
            url.url.split("/")[-1]
            for url in urls
            if url.is_shortcut and url.origin_type == "folder"
        ]
        folder_query = Q(token__in=valid_folder_token) | Q(
            parent_folder_id=webtop_foler.id
        )
        folders_shortcut = Folder.objects.filter(folder_query)
        for folder in folders_shortcut:
            link = f"{parsed_url.scheme}://{parsed_url.netloc}/{folder.token}"
            folder_url = urls.filter(url=link)
            temp = {
                "type": "folder",
                "name": folder.name,
                "is_shortcut": True if folder_url.exists() else False,
                "link": link,
            }
            items.append(temp)

        valid_file_token = [
            url.url.split("/")[-1]
            for url in urls
            if url.is_shortcut and url.origin_type == "file"
        ]
        file_query = Q(token__in=valid_file_token) | Q(folder=webtop_foler)
        files_shortcut = File.objects.filter(file_query)
        for file in files_shortcut:
            link = f"{parsed_url.scheme}://{parsed_url.netloc}/{file.token}"
            file_url = urls.filter(url=link)
            temp = {
                "type": "file",
                "name": file.name,
                "is_shortcut": True if file_url.exists() else False,
                "link": link,
            }
            items.append(temp)

        for url in urls.filter(is_shortcut=False):
            temp = {
                "type": "url",
                "name": url.url,
                "is_shortcut": False,
                "link": url.url,
            }
            items.append(temp)

        response = {
            "payload": {"panel": items},
        }
        return JsonResponse(response, status=200)


def get_folder_name(url, origin_type):
    token = url.split("/")[-1]
    try:
        if origin_type == "folder":
            item = Folder.objects.get(token=token)
        else:
            item = File.objects.get(token=token)
    except (Folder.DoesNotExist, File.DoesNotExist):
        item = None

    return item.name if item else None
