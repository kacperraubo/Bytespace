import { setFolderPrivacy } from '../api/setFolderPrivacy.js';
import { getInputValue } from '../utilities/inputs.js';

const folderId = getInputValue('folder-id', parseInt);
const setPrivacyButton = document.querySelector(
    '.privacy-setting.view-setting',
);

if (setPrivacyButton) {
    const activeIcon = setPrivacyButton.querySelector('.active-icon');
    const inactiveIcon = setPrivacyButton.querySelector('.inactive-icon');
    let isPublic = setPrivacyButton.dataset.isPublic === 'true';

    setPrivacyButton.addEventListener('click', async () => {
        isPublic = !isPublic;

        const { success, errorMessage } = await setFolderPrivacy({
            id: folderId,
            isPublic,
        });

        if (!success) {
            alert(errorMessage ? errorMessage : 'Failed to update privacy');
            return;
        }

        setPrivacyButton.dataset.isPublic = isPublic ? 'true' : 'false';
        setPrivacyButton.classList.toggle('active', isPublic);

        activeIcon.classList.toggle('hidden', !isPublic);
        inactiveIcon.classList.toggle('hidden', isPublic);
    });
}
