import { getInputValue } from '../utilities/inputs.js';
import { downloadFile } from '../api/downloadFile.js';

const downloadButton = document.querySelector('.download-button');
const fileId = getInputValue('file-id', parseInt);
const fileName = getInputValue('file-name');

downloadButton.addEventListener('click', async () => {
    const { success, response, blob, errorMessage } = await downloadFile({
        fileId,
    });

    if (!success) {
        alert(errorMessage ? errorMessage : 'Failed to download file');
        return;
    }

    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = fileName;
    a.click();
});
