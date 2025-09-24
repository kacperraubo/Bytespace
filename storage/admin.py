from django.contrib import admin

from storage.models import File, Folder, HardDrive, Url


class FolderAdmin(admin.ModelAdmin):
    list_display = ("user", "name", "parent_folder_id")
    list_filter = ("user",)
    search_fields = ("user",)


class FileAdmin(admin.ModelAdmin):
    list_display = ("folder", "file")
    list_filter = ("folder",)
    search_fields = ("folder",)


class UrlAdmin(admin.ModelAdmin):
    list_display = ("folder", "url")
    list_filter = ("folder",)
    search_fields = ("folder",)


class HardDriveAdmin(admin.ModelAdmin):
    list_display = ("user", "memory_limit", "used_memory")
    list_filter = ("user",)
    search_fields = ("user",)


admin.site.register(Folder, FolderAdmin)
admin.site.register(File, FileAdmin)
admin.site.register(Url, UrlAdmin)
admin.site.register(HardDrive, HardDriveAdmin)
