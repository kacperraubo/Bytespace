import { generateRequestHeaders } from './generateRequestHeaders.js';

const downloadFile = async ({ fileId }) => {
    const url = `/file/${fileId}/download`;

    const response = await fetch(url, {
        headers: generateRequestHeaders(),
    });

    const returnValue = {
        success: true,
        blob: null,
        error: null,
        errorMessage: null,
        response: response,
    };

    try {
        if (response.ok) {
            const blob = await response.blob();
            returnValue.blob = blob;
        } else {
            returnValue.success = false;
            const json = await response.json();
            returnValue.error = json.payload.error;
            returnValue.errorMessage = json.payload.error.message;
        }
    } catch (error) {
        returnValue.success = false;
        returnValue.error = error;
    }

    return returnValue;
};

export { downloadFile };
