import { getCsrfToken } from '../utilities/csrf.js';
import { deleteResource } from '../api/deleteResource.js';
import { downloadFile } from '../api/downloadFile.js';

const resources = document.querySelectorAll('.resource-list .resource');
const dependantItems = document.querySelectorAll('.requires-selection');
const requiresFileSelection = document.querySelectorAll(
    '.requires-file-selection',
);
const unavailableWhenSelected = document.querySelectorAll(
    '.unavailable-when-selecting',
);

const selectAllButton = document.querySelector('.select-all-button');
const selectAllButtonSelectedIcon =
    selectAllButton.querySelector('.selected-icon');
const selectAllButtonNotSelectedIcon =
    selectAllButton.querySelector('.not-selected-icon');

const downloadButton = document.querySelector('.task-bar .download-button');
const deleteButton = document.querySelector('.task-bar .delete-button');

let selection = [];

const filteredResources = () => {
    return Array.from(resources).filter((resource) => {
        return !resource.classList.contains('hidden');
    });
};

const updateUiForSelection = () => {
    if (selection.length === 0) {
        dependantItems.forEach((item) => {
            item.classList.add('hidden');
        });

        unavailableWhenSelected.forEach((item) => {
            item.classList.remove('hidden');
        });

        requiresFileSelection.forEach((item) => {
            item.classList.add('hidden');
        });
    } else {
        dependantItems.forEach((item) => {
            item.classList.remove('hidden');
        });

        unavailableWhenSelected.forEach((item) => {
            item.classList.add('hidden');
        });

        const hasFile = selection.some((resource) => {
            return resource.dataset.type === 'file';
        });

        if (hasFile) {
            requiresFileSelection.forEach((item) => {
                item.classList.remove('hidden');
            });
        } else {
            requiresFileSelection.forEach((item) => {
                item.classList.add('hidden');
            });
        }
    }

    if (selection.length && selection.length === filteredResources().length) {
        selectAllButtonSelectedIcon.classList.remove('hidden');
        selectAllButtonNotSelectedIcon.classList.add('hidden');
    } else {
        selectAllButtonSelectedIcon.classList.add('hidden');
        selectAllButtonNotSelectedIcon.classList.remove('hidden');
    }

    for (const resource of resources) {
        if (selection.includes(resource)) {
            const selectedIcon = resource.querySelector('.selected-icon');
            const notSelectedIcon =
                resource.querySelector('.not-selected-icon');

            selectedIcon.classList.remove('hidden');
            notSelectedIcon.classList.add('hidden');
        } else {
            const selectedIcon = resource.querySelector('.selected-icon');
            const notSelectedIcon =
                resource.querySelector('.not-selected-icon');

            selectedIcon.classList.add('hidden');
            notSelectedIcon.classList.remove('hidden');
        }
    }
};

resources.forEach((resource) => {
    const selectButton = resource.querySelector('.select-button');

    selectButton.addEventListener('click', () => {
        if (selection.includes(resource)) {
            selection.splice(selection.indexOf(resource), 1);
        } else {
            selection.push(resource);
        }

        updateUiForSelection();
    });
});

selectAllButton.addEventListener('click', () => {
    if (selection.length === filteredResources().length) {
        selection = [];
    } else {
        selection = Array.from(filteredResources());
    }

    updateUiForSelection();
});

downloadButton.addEventListener('click', async () => {
    const files = selection.filter((resource) => {
        return resource.dataset.type === 'file';
    });

    for (const file of files) {
        const { response, success, blob, errorMessage } = await downloadFile({
            fileId: file.dataset.id,
        });

        if (!success) {
            alert(errorMessage ? errorMessage : 'Failed to download file');
            return;
        }

        const contentType = response.headers.get('content-type');

        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = file.dataset.name;
        a.click();

        URL.revokeObjectURL(url);
    }
});

deleteButton.addEventListener('click', async () => {
    if (!confirm('Are you sure you want to delete the selected resources?')) {
        return;
    }

    for (const resource of selection) {
        const type = resource.dataset.type;
        const id = resource.dataset.id;
        await deleteResource({ type, id });
    }

    window.location.reload();
});

const removeHiddenElementsFromSelection = () => {
    selection = selection.filter((resource) => {
        return !resource.classList.contains('hidden');
    });

    updateUiForSelection();
};

export { removeHiddenElementsFromSelection };
