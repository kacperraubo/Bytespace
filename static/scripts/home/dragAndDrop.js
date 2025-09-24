import { transferResource } from '../api/transferResource.js';
import { moveResource } from '../api/moveResource.js';

document.addEventListener('DOMContentLoaded', async () => {
    const resourceList = document.querySelector('.resource-list');

    if (!resourceList) {
        return;
    }

    let resources = [...resourceList.querySelectorAll('.resource')];
    const moveResourceIcons = [...document.querySelectorAll('.move-button')];
    const resourcesMovableBetweenFolders = [
        ...document.querySelectorAll('.resource-list .resource'),
    ];
    const targetFolders = [
        ...document.querySelectorAll('.resource-list .resource.folder'),
        ...document.querySelectorAll(
            '.resource-history .resource:not(.current)',
        ),
    ];

    let dragType = null;
    let draggedResource = null;
    let wasDropped = false;

    const allowDrop = (event) => {
        event.stopPropagation();
        event.preventDefault();

        if (dragType === 'moveBetweenFolders') {
            event.dataTransfer.dropEffect = 'copy';
        } else if (dragType === 'moveWithinFolder') {
            event.dataTransfer.dropEffect = 'move';
        }
    };

    const movingBetweenFolders = () => {
        return dragType && dragType === 'moveBetweenFolders';
    };

    const movingWithinFolder = () => {
        return dragType && dragType === 'moveWithinFolder';
    };

    const resetDragState = () => {
        if (resourceList.contains(placeholder)) {
            resourceList.removeChild(placeholder);
        }

        placeholder.innerHTML = '';

        dragType = null;
        draggedResource = null;
        wasDropped = false;
    };

    const insertDraggedItem = async (event) => {
        event.preventDefault();
        event.stopPropagation();

        const index = Array.from(resourceList.children).indexOf(placeholder);

        if (index === -1) {
            alert('Something went wrong. Please try again.');
            resourceList.insertBefore(draggedResource, placeholder);
            resetDragState();
        }

        const { success, errorMessage } = await moveResource({
            type: draggedResource.dataset.type,
            id: draggedResource.dataset.id,
            index,
        });

        if (!success) {
            alert(errorMessage ? errorMessage : 'Failed to move resource');
            resetDragState();
            return;
        }

        resourceList.insertBefore(draggedResource, placeholder);
        resources = [...resourceList.querySelectorAll('.resource')];
        resetDragState();
    };

    let placeholder = document.createElement('li');
    placeholder.classList.add('placeholder', 'resource');

    placeholder.addEventListener('dragover', (event) => {
        allowDrop(event);
    });
    placeholder.addEventListener('drop', async (event) => {
        if (movingWithinFolder() && draggedResource) {
            wasDropped = true;
            await insertDraggedItem(event);
            dragType = null;
        }
    });

    const betweenFolderDragStart = (event) => {
        if (movingWithinFolder()) {
            return;
        }

        dragType = 'moveBetweenFolders';
        draggedResource = event.target.closest('.resource');
    };

    const dropIntoFolder = async (event) => {
        if (!movingBetweenFolders()) {
            return;
        }

        const { success, errorMessage } = await transferResource({
            type: draggedResource.dataset.type,
            id: draggedResource.dataset.id,
            destinationFolderId: event.currentTarget.dataset.id,
        });

        if (!success) {
            alert(errorMessage ? errorMessage : 'Failed to move resource');
            resetDragState();
            return;
        }

        const movedResource = document.querySelector(
            `.resource[data-type="${draggedResource.dataset.type}"][data-id="${draggedResource.dataset.id}"]`,
        );

        movedResource.remove();

        if (resourceList.children.length === 0) {
            document.querySelector('.empty-state').classList.remove('hidden');
        } else {
            document.querySelector('.empty-state').classList.add('hidden');
        }

        resetDragState();
    };

    resourcesMovableBetweenFolders.forEach((resource) => {
        resource.addEventListener('dragstart', betweenFolderDragStart);
        resource.addEventListener('dragend', () => {
            if (movingBetweenFolders() && !wasDropped) {
                resetDragState();
            }
        });
    });

    targetFolders.forEach((folder) => {
        folder.addEventListener('dragover', allowDrop);
        folder.addEventListener('drop', (event) => {
            wasDropped = true;
            dropIntoFolder(event);
        });
    });

    moveResourceIcons.forEach((icon) => {
        icon.addEventListener('dragstart', (event) => {
            if (movingBetweenFolders()) {
                return;
            }

            dragType = 'moveWithinFolder';
            draggedResource = event.target.closest('.resource');
            const draggedItemNextSibling = draggedResource.nextSibling;

            placeholder.innerHTML = draggedResource.innerHTML;
            placeholder.dataset.originalIndex =
                resources.indexOf(draggedResource);

            if (draggedResource.dataset.type === 'folder') {
                placeholder.classList.add('folder');
                placeholder.classList.remove('note');
            } else {
                placeholder.classList.add('note');
                placeholder.classList.remove('folder');
            }

            setTimeout(() => {
                draggedResource.remove();
                resources = resources.filter(
                    (resource) => resource !== draggedResource,
                );
                resourceList.insertBefore(placeholder, draggedItemNextSibling);
            }, 0);
        });

        icon.addEventListener('dragend', async (event) => {
            if (!wasDropped) {
                await insertDraggedItem(event);
            }
        });
    });

    resources.forEach((resource) => {
        resource.addEventListener('dragenter', (event) => {
            event.preventDefault();
        });
        resource.addEventListener('dragover', (event) => {
            if (!movingWithinFolder()) {
                return;
            }

            if (resources.indexOf(resource) !== -1) {
                resourceList.insertBefore(
                    placeholder,
                    resources[resources.indexOf(resource)],
                );
            }
        });

        resource.addEventListener('drop', async (event) => {
            wasDropped = true;

            if (movingWithinFolder()) {
                await insertDraggedItem(event);
            }
        });
    });

    resourceList.addEventListener('dragover', (event) => {
        if (movingWithinFolder()) {
            allowDrop(event);
        }
    });

    resourceList.addEventListener('drop', async (event) => {
        if (movingWithinFolder() && draggedResource) {
            wasDropped = true;
            await insertDraggedItem(event);
        }
    });

    document.body.addEventListener('dragover', (event) => {
        if (movingWithinFolder()) {
            allowDrop(event);

            if (
                event.target.lastChild !== placeholder &&
                event.pageY > resourceList.getBoundingClientRect().bottom
            ) {
                if (resourceList.contains(placeholder)) {
                    resourceList.removeChild(placeholder);
                }

                resourceList.appendChild(placeholder);
            }
        }
    });

    document.body.addEventListener('drop', async (event) => {
        if (movingWithinFolder() && draggedResource) {
            wasDropped = true;
            await insertDraggedItem(event);
        }
    });
});
