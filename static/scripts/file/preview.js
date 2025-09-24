import { downloadFile } from '../api/downloadFile.js';
import { getInputValue } from '../utilities/inputs.js';

const fileId = getInputValue('file-id', parseInt);

const loadingPreview = document.querySelector('.preview.loading');
const errorPreview = document.querySelector('.preview.error');
const unknownFileTypePreview = document.querySelector(
    '.preview.unknown-file-type',
);

const imagePreview = document.querySelector('.preview.image');
const pdfPreview = document.querySelector('.preview.pdf');
const audioPreview = document.querySelector('.preview.audio');
const videoPreview = document.querySelector('.preview.video');
const textPreview = document.querySelector('.preview.text');

document.addEventListener('DOMContentLoaded', async () => {
    const { success, response, blob, errorMessage } = await downloadFile({
        fileId,
    });

    if (!success) {
        loadingPreview.classList.add('hidden');
        errorPreview.classList.remove('hidden');
        alert(errorMessage ? errorMessage : 'Failed to download file');
        return;
    }

    const contentType = response.headers.get('content-type');

    if (contentType.startsWith('image/')) {
        const url = URL.createObjectURL(blob);
        imagePreview.querySelector('img').src = url;
        loadingPreview.classList.add('hidden');
        imagePreview.classList.remove('hidden');
        return;
    }

    if (contentType === 'application/pdf') {
        const url = URL.createObjectURL(blob);
        pdfPreview.querySelector('iframe').src = url;
        loadingPreview.classList.add('hidden');
        pdfPreview.classList.remove('hidden');
        return;
    }

    if (contentType.startsWith('audio/')) {
        const url = URL.createObjectURL(blob);
        audioPreview.querySelector('audio').src = url;
        loadingPreview.classList.add('hidden');
        audioPreview.classList.remove('hidden');
        return;
    }

    if (contentType.startsWith('video/')) {
        const url = URL.createObjectURL(blob);
        videoPreview.querySelector('video').src = url;
        loadingPreview.classList.add('hidden');
        videoPreview.classList.remove('hidden');
        return;
    }

    if (contentType.startsWith('text/')) {
        const text = await blob.text();
        textPreview.querySelector('.text').textContent = text;
        loadingPreview.classList.add('hidden');
        textPreview.classList.remove('hidden');
        return;
    }

    loadingPreview.classList.add('hidden');
    unknownFileTypePreview.classList.remove('hidden');
});
