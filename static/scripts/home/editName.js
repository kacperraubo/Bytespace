import { editResourceName } from '../api/editResourceName.js';
import { applySearch, updateNameForResource } from './search.js';

const resources = document.querySelectorAll('.resource-list .resource');
const currentFolder = document.querySelector('.resource-history .current');

resources.forEach((resource) => {
    const editNameButton = resource.querySelector('.edit-button');

    editNameButton.addEventListener('click', async (event) => {
        const type = resource.dataset.type;
        const currentName =
            type === 'url' ? resource.dataset.url : resource.dataset.name;

        const newName = prompt(
            `Enter new ${type === 'url' ? 'URL' : 'name'}: `,
            currentName,
        );

        if (!newName || !newName.trim()) {
            return;
        }

        const { success, errorMessage } = await editResourceName({
            type,
            id: resource.dataset.id,
            name: newName,
        });

        if (!success) {
            alert(errorMessage ? errorMessage : 'Failed to update name');
            return;
        }

        if (type === 'url') {
            resource.dataset.url = newName;
        } else {
            resource.dataset.name = newName;
        }

        resource.querySelector('.name').textContent = newName;
        updateNameForResource(resource, newName);
        applySearch();
    });
});

if (currentFolder && !(currentFolder.dataset.isRoot === 'true')) {
    const editNameButton = currentFolder.querySelector('.edit-button');

    editNameButton.addEventListener('click', async (event) => {
        const newName = prompt('Enter new name', editNameButton.dataset.name);

        if (!newName || !newName.trim()) {
            return;
        }

        const { success, errorMessage } = await editResourceName({
            type: 'folder',
            id: currentFolder.dataset.id,
            name: newName,
        });

        if (!success) {
            alert(errorMessage ? errorMessage : 'Failed to update name');
            return;
        }

        currentFolder.dataset.name = newName;
        editNameButton.dataset.name = newName;
        currentFolder.querySelector('.name').textContent = newName;
    });
}
