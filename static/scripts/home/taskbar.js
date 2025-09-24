import { createFolder } from '../api/createFolder.js';
import { uploadFiles } from '../api/uploadFiles.js';
import { createUrl } from '../api/createUrl.js';
import { getInputValue } from '../utilities/inputs.js';

const taskBar = document.querySelector('.task-bar');
const createFolderButton = taskBar.querySelector('.create-folder-button');
const uploadFilesButton = taskBar.querySelector('.upload-files-button');
const createUrlButton = taskBar.querySelector('.create-url-button');
const folderId = getInputValue('folder-id', parseInt);

createFolderButton.addEventListener('click', async () => {
    const name = prompt('Enter folder name:');

    if (!name) {
        return;
    }

    const { success, payload, errorMessage } = await createFolder({
        parentFolderId: folderId,
        name,
    });

    if (!success) {
        alert(errorMessage ? errorMessage : 'Failed to create folder');
    }

    window.location.href = payload.url;
});

uploadFilesButton.addEventListener('click', async () => {
    const fileInput = document.createElement('input');

    fileInput.addEventListener('change', async () => {
        const files = fileInput.files;

        const { success, payload, errorMessage } = await uploadFiles({
            parentFolderId: folderId,
            files,
        });

        if (!success) {
            alert(errorMessage ? errorMessage : 'Failed to upload files');
            fileInput.remove();
            return;
        }

        window.location.href = payload.url;
    });

    fileInput.type = 'file';
    fileInput.multiple = true;
    fileInput.click();
});

createUrlButton.addEventListener('click', async () => {
    const url = prompt('Enter URL:');

    if (!url) {
        return;
    }

    const { success, payload, errorMessage } = await createUrl({
        parentFolderId: folderId,
        url,
    });

    if (!success) {
        alert(errorMessage ? errorMessage : 'Failed to create URL');
        return;
    }

    window.location.href = payload.url;
});
