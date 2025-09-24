from django.urls import path

from . import views

urlpatterns = [
    # fmt: off
    path("", views.FolderView.as_view(), name="home"),
    path("", views.FolderView.as_view(), name="folder"),
    
    path("folder/create", views.CreateFolder.as_view(), name="create_folder"),
    path("file/upload", views.UploadFiles.as_view(), name="upload_files"),
    path("url/create", views.CreateUrl.as_view(), name="create_url"),
    
    path("<str:type>/<int:id>/delete", views.DeleteResource.as_view(), name="delete_resource"),
    path("<str:type>/<int:id>/edit/name", views.EditResourceName.as_view(), name="edit_resource_name"),
    path("<str:type>/<int:id>/transfer", views.TransferResource.as_view(), name="transfer_resource"),
    path("<str:type>/<int:id>/move", views.MoveResource.as_view(), name="move_resource"),

    path("folder/<int:id>/edit/privacy", views.EditFolderPrivacy.as_view(), name="edit_folder_privacy"),
        
    path("file/<int:id>", views.FileView.as_view(), name="file"),
    path("file/<int:id>/download", views.DownloadFile.as_view(), name="download_file"),
    
    path("<str:folder_token>", views.FolderView.as_view(), name="folder"),
    # fmt: on
]
